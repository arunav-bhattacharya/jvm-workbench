package workbench.nio.l07

import org.eclipse.jetty.io.Content
import org.eclipse.jetty.server.Handler
import org.eclipse.jetty.server.Request
import org.eclipse.jetty.server.Response
import org.eclipse.jetty.server.Server
import org.eclipse.jetty.server.ServerConnector
import org.eclipse.jetty.util.Callback
import org.eclipse.jetty.util.VirtualThreads
import org.eclipse.jetty.util.thread.QueuedThreadPool
import org.eclipse.jetty.util.thread.ThreadPool
import org.eclipse.jetty.util.thread.VirtualThreadPool
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/**
 * 40 requests at the same moment to a handler that blocks for 300 ms, on three kinds of thread pool.
 * Argument: the permits of the VirtualThreadPool (default 8).
 */
private val loadClient = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).version(HttpClient.Version.HTTP_1_1).build()

private class KtSlowPriceDesk : Handler.Abstract() {
    val inFlight = AtomicInteger()
    val max = AtomicInteger()

    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        max.accumulateAndGet(inFlight.incrementAndGet()) { a, b -> maxOf(a, b) }
        try {
            Thread.sleep(300)                                       // the slow lookup in a database
        } finally {
            inFlight.decrementAndGet()
        }
        Content.Sink.write(response, true, "ok", callback)
        return true
    }
}

private fun runLoad(label: String, pool: ThreadPool) {
    val desk = KtSlowPriceDesk()
    val server = Server(pool)
    val connector = ServerConnector(server).apply { host = "127.0.0.1"; port = 0 }
    server.addConnector(connector)
    server.handler = desk
    server.start()
    val uri = URI.create("http://127.0.0.1:${connector.localPort}/")
    val t0 = System.nanoTime()
    val calls = List(40) { loadClient.sendAsync(HttpRequest.newBuilder(uri).build(), HttpResponse.BodyHandlers.ofString()) }
    calls.forEach { it.get(30, TimeUnit.SECONDS) }
    println("%-34s selectors=%d, 40 x 300 ms -> %,5d ms, at most %2d in the handler at once".format(
        label, connector.selectorManager.selectorCount, (System.nanoTime() - t0) / 1_000_000, desk.max.get()))
    server.stop()
}

fun main(args: Array<String>) {
    System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn")   // no INFO lines of Jetty
    runLoad("QueuedThreadPool(12)", QueuedThreadPool(12))
    val withVirtual = QueuedThreadPool(12)
    withVirtual.virtualThreadsExecutor = VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-")
    runLoad("QueuedThreadPool(12) + virtual", withVirtual)
    val permits = args.getOrNull(0)?.toInt() ?: 8
    runLoad("VirtualThreadPool($permits)", VirtualThreadPool(permits))
}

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
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse

/**
 * The threads of a Jetty 12 server. First: the acceptors, the selectors and the pool, for three sizes of the pool.
 * Then: the thread that runs a handler, for the two labels, with and without a virtual threads executor.
 */
private val client = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build()

private fun where() = Thread.currentThread().let { "${it.name} virtual=${it.isVirtual}" }

private class KtBlocking : Handler.Abstract() {                       // declares BLOCKING
    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        Content.Sink.write(response, true, where(), callback)
        return true
    }
}

private class KtNonBlocking : Handler.Abstract.NonBlocking() {        // declares NON_BLOCKING
    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        Content.Sink.write(response, true, where(), callback)
        return true
    }
}

private fun startServer(pool: ThreadPool, handler: Handler): Server = Server(pool).apply {
    addConnector(ServerConnector(this).apply { host = "127.0.0.1"; port = 0 })
    this.handler = handler
    start()
}

private fun get(server: Server): String {
    val port = (server.connectors[0] as ServerConnector).localPort
    return client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:$port/")).build(), HttpResponse.BodyHandlers.ofString()).body()
}

fun main() {
    System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn")   // no INFO lines of Jetty
    println("cpus=${Runtime.getRuntime().availableProcessors()}")
    for (max in listOf(200, 64, 12)) {
        val pool = if (max == 200) QueuedThreadPool() else QueuedThreadPool(max)
        val server = startServer(pool, KtBlocking())
        val c = server.connectors[0] as ServerConnector
        println("QueuedThreadPool min=%d max=%-3d -> acceptors=%d selectors=%d, threads started=%d, leased=%d".format(
            pool.minThreads, pool.maxThreads, c.acceptors, c.selectorManager.selectorCount, pool.threads, pool.leasedThreads))
        server.stop()
    }
    for (virtual in listOf(false, true)) {
        for (blocking in listOf(true, false)) {
            val pool = QueuedThreadPool()
            if (virtual) pool.virtualThreadsExecutor = VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-")
            val server = startServer(pool, if (blocking) KtBlocking() else KtNonBlocking())
            println((if (virtual) "[pool + virtual threads] " else "[platform pool]          ") +
                (if (blocking) "BLOCKING handler     -> " else "NON_BLOCKING handler -> ") + get(server))
            server.stop()
        }
    }
}

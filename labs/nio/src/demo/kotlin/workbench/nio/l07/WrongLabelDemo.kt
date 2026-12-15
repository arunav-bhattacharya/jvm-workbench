package workbench.nio.l07

import org.eclipse.jetty.io.Content
import org.eclipse.jetty.server.Handler
import org.eclipse.jetty.server.Request
import org.eclipse.jetty.server.Response
import org.eclipse.jetty.server.Server
import org.eclipse.jetty.server.ServerConnector
import org.eclipse.jetty.util.Callback
import org.eclipse.jetty.util.thread.QueuedThreadPool
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.util.TreeSet
import java.util.concurrent.TimeUnit

/**
 * One selector and a price lookup that sleeps for 300 ms. The same body has the label BLOCKING in the first run
 * and the label NON_BLOCKING in the second run. Four price requests arrive at the same moment, each on its own
 * connection. 50 ms later, a request to /status arrives: it does not sleep. How long does each one wait?
 * Argument: the number of price requests (default 4).
 */
private val labelClient = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).version(HttpClient.Version.HTTP_1_1).build()

private fun serve(request: Request, response: Response, callback: Callback): Boolean {
    if (request.httpURI.path != "/status") Thread.sleep(300)             // the slow lookup of a price
    Content.Sink.write(response, true, Thread.currentThread().name.replace(Regex("qtp\\d+"), "qtp"), callback)
    return true
}

private class KtHonest : Handler.Abstract() {                      // the label BLOCKING
    override fun handle(request: Request, response: Response, callback: Callback): Boolean = serve(request, response, callback)
}

private class KtWrong : Handler.Abstract.NonBlocking() {           // the label NON_BLOCKING, and the body still sleeps
    override fun handle(request: Request, response: Response, callback: Callback): Boolean = serve(request, response, callback)
}

private fun runLabel(label: String, handler: Handler, requests: Int) {
    val server = Server(QueuedThreadPool())
    val connector = ServerConnector(server, 1, 1).apply { host = "127.0.0.1"; port = 0 }   // 1 acceptor and 1 selector
    server.addConnector(connector)
    server.handler = handler
    server.start()
    val base = "http://127.0.0.1:${connector.localPort}"
    val t0 = System.nanoTime()
    val prices = List(requests) { labelClient.sendAsync(HttpRequest.newBuilder(URI.create("$base/price")).build(), HttpResponse.BodyHandlers.ofString()) }
    Thread.sleep(50)                                                     // the price requests are in the server
    val s0 = System.nanoTime()
    labelClient.send(HttpRequest.newBuilder(URI.create("$base/status")).build(), HttpResponse.BodyHandlers.ofString())
    val statusMs = (System.nanoTime() - s0) / 1_000_000
    val threads = TreeSet(prices.map { it.get(30, TimeUnit.SECONDS).body() })
    println("%-28s %d x 300 ms -> %,5d ms on %d thread(s), /status waited %,5d ms".format(
        label, requests, (System.nanoTime() - t0) / 1_000_000, threads.size, statusMs))
    server.stop()
}

fun main(args: Array<String>) {
    System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn")   // no INFO lines of Jetty
    val requests = args.getOrNull(0)?.toInt() ?: 4
    runLabel("Handler.Abstract", KtHonest(), requests)
    runLabel("Handler.Abstract.NonBlocking", KtWrong(), requests)
}

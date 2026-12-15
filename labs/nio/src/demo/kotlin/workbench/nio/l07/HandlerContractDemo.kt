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
import java.time.Duration
import java.util.concurrent.CompletableFuture
import java.util.concurrent.TimeUnit

/**
 * The contract of handle(Request, Response, Callback), in five handlers. The client waits 1 second for a response.
 * 1. true, and the callback is complete in handle.   2. false.
 * 3. true, and the callback is complete 200 ms later, on a different thread.   4. true, and nobody completes the callback.
 * 5. true, and the handler reads the body of a POST with no blocking call.
 */
private val contractClient = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build()

private fun thread() = Thread.currentThread().name.replace(Regex("qtp\\d+"), "qtp")

private class KtDone : Handler.Abstract() {
    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        Content.Sink.write(response, true, "written in handle on ${thread()}", callback)   // completes the callback
        return true                                                                        // this request is mine
    }
}

private class KtNotMine : Handler.Abstract() {
    override fun handle(request: Request, response: Response, callback: Callback): Boolean = false   // not mine: Jetty answers
}

private class KtLater : Handler.Abstract.NonBlocking() {
    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        val handleThread = thread()
        CompletableFuture.delayedExecutor(200, TimeUnit.MILLISECONDS).execute {
            Content.Sink.write(response, true, "handle on $handleThread, written on ${thread()}", callback)
        }
        return true                                                                        // handle returns at once
    }
}

private class KtNever : Handler.Abstract.NonBlocking() {
    override fun handle(request: Request, response: Response, callback: Callback): Boolean = true   // the promise is broken
}

private class KtEcho : Handler.Abstract.NonBlocking() {
    override fun handle(request: Request, response: Response, callback: Callback): Boolean {
        Content.Source.asStringAsync(request, Charsets.UTF_8).whenComplete { body, failure ->
            if (failure != null) {
                Response.writeError(request, response, callback, failure)                   // completes the callback
            } else {
                Content.Sink.write(response, true, "echo: $body", callback)                 // completes the callback
            }
        }
        return true                                                                        // before the body is here
    }
}

private fun runContract(label: String, handler: Handler) {
    val server = Server(QueuedThreadPool())
    val connector = ServerConnector(server).apply { host = "127.0.0.1"; port = 0 }
    server.addConnector(connector)
    server.handler = handler
    server.start()
    val post = handler is KtEcho
    val request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:${connector.localPort}/")).timeout(Duration.ofSeconds(1))
        .method(if (post) "POST" else "GET", HttpRequest.BodyPublishers.ofString(if (post) "letter-42" else "")).build()
    val t0 = System.nanoTime()
    val result = try {
        val r = contractClient.send(request, HttpResponse.BodyHandlers.ofString())
        "${r.statusCode()}" + if (r.statusCode() == 200) " \"${r.body()}\"" else ""
    } catch (e: Exception) {
        "no response: ${e.javaClass.simpleName}"
    }
    println("%-42s -> %s, after %,d ms".format(label, result, (System.nanoTime() - t0) / 1_000_000))
    server.stop()
}

fun main() {
    System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn")   // no INFO lines of Jetty
    runContract("true, callback complete in handle", KtDone())
    runContract("false", KtNotMine())
    runContract("true, callback complete 200 ms later", KtLater())
    runContract("true, callback never complete", KtNever())
    runContract("true, body of a POST read with no block", KtEcho())
}

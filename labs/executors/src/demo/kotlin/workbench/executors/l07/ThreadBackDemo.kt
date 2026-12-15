package workbench.executors.l07

import com.sun.net.httpserver.HttpExchange
import com.sun.net.httpserver.HttpServer
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.time.Duration
import java.util.concurrent.CompletableFuture
import java.util.concurrent.CompletionException
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

private var t0 = 0L
private var base = ""
private var clientLimit = false
private val client = HttpClient.newHttpClient()

private fun log(msg: String) =
    println("%5d ms  %-38s %s".format((System.nanoTime() - t0) / 1_000_000, Thread.currentThread().name, msg))

/** The call itself: it holds its thread until the supplier answers, or until the limit of the request. */
private fun get(path: String): String {
    val request = HttpRequest.newBuilder(URI.create(base + path))
    if (clientLimit) request.timeout(Duration.ofMillis(150))                // the time limit of the call
    return client.send(request.build(), HttpResponse.BodyHandlers.ofString()).body()
}

private fun ask(name: String, path: String, io: ExecutorService): CompletableFuture<String> {
    val price = CompletableFuture.supplyAsync({
        try {
            val body = get(path)
            log("$name: the call returned $body, the thread is free")
            body
        } catch (e: Exception) {
            log("$name: the call ended with ${e.javaClass.simpleName}, the thread is free")
            throw CompletionException(e)
        }
    }, io).orTimeout(200, TimeUnit.MILLISECONDS)                            // the time limit of the caller
    price.whenComplete { v, ex ->
        log("$name: the future " + if (ex == null) "has $v" else "failed with ${(ex.cause ?: ex).javaClass.simpleName}")
    }
    return price
}

private fun reply(exchange: HttpExchange, ms: Long, body: String) {
    try {
        exchange.use {
            Thread.sleep(ms)
            it.sendResponseHeaders(200, body.length.toLong())
            it.responseBody.write(body.toByteArray())
        }
    } catch (e: Exception) {
        // the client closed the connection before the answer
    }
}

/**
 * A pool of 2 threads makes HTTP calls to two suppliers on this computer: /slow answers after 1,500 ms, /fast at once.
 * Each future has orTimeout(200 ms). Pass "client" to give each HTTP request its own time limit of 150 ms.
 */
fun main(args: Array<String>) {
    clientLimit = args.firstOrNull() == "client"
    val server = HttpServer.create(InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0)
    server.createContext("/slow") { exchange -> reply(exchange, 1500, "19.80") }
    server.createContext("/fast") { exchange -> reply(exchange, 0, "21.50") }
    server.executor = Executors.newVirtualThreadPerTaskExecutor()
    server.start()
    base = "http://127.0.0.1:${server.address.port}"
    Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        repeat(2) {                                                         // start the threads, open a connection
            CompletableFuture.supplyAsync({ "%5d".format(0) }, io).orTimeout(1, TimeUnit.SECONDS).join()
            get("/fast")
        }
        t0 = System.nanoTime()                                              // the clock starts here
        log("starts two calls to the slow supplier")
        ask("slow 1", "/slow", io)
        ask("slow 2", "/slow", io)
        Thread.sleep(300)
        log("starts one call to the fast supplier")
        ask("fast", "/fast", io).handle { v, _ -> v }.join()
    }   // close() waits for each call that still holds a thread
    log("the pool closed")
    client.close()
    server.stop(0)
}

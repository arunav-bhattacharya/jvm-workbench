package workbench.flows.l08

import com.sun.net.httpserver.HttpServer
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.future.await
import kotlinx.coroutines.reactive.asFlow
import kotlinx.coroutines.runBlocking
import org.reactivestreams.FlowAdapters
import reactor.core.publisher.Flux
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse.BodyHandlers

// A local server on a free port of 127.0.0.1: it writes five lines, 50 ms apart.
object SlowPlates {
    @JvmStatic fun start(): HttpServer = HttpServer.create(InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0).apply {
        createContext("/plates") { exchange ->
            exchange.sendResponseHeaders(200, 0)
            exchange.responseBody.use { out ->
                for (i in 1..5) { out.write("plate $i\n".toByteArray()); out.flush(); Thread.sleep(50) }
            }
        }
        start()
    }
}

// The JDK has its own Reactive Streams types in java.util.concurrent.Flow. FlowAdapters changes one type into the other.
fun main() = runBlocking {
    println("== 1. a JDK publisher with 150 items, collected as a flow")
    val requests = mutableListOf<Long>()
    val jdkPublisher: java.util.concurrent.Flow.Publisher<Int> =
        FlowAdapters.toFlowPublisher(Flux.range(1, 150).doOnRequest { requests += it })
    val items = FlowAdapters.toPublisher(jdkPublisher).asFlow().toList()
    println("  items=${items.size}, requests=$requests")

    println("== 2. the body of an HTTP response as a flow (REAL time, your numbers differ)")
    val server = SlowPlates.start()
    HttpClient.newHttpClient().use { client ->
        val request = HttpRequest.newBuilder(URI("http://127.0.0.1:${server.address.port}/plates")).build()
        val response = client.sendAsync(request, BodyHandlers.ofPublisher()).await()   // one value: await()
        val t0 = System.nanoTime()
        val lines = FlowAdapters.toPublisher(response.body()).asFlow()                  // many values: asFlow()
            .map { chunks -> chunks.joinToString("") { Charsets.UTF_8.decode(it).toString() }.trim() }
            .map { "$it at ${(System.nanoTime() - t0) / 1_000_000} ms" }
            .toList()
        println("  status=${response.statusCode()}")
        lines.forEach { println("  $it") }
    }
    server.stop(0)
}

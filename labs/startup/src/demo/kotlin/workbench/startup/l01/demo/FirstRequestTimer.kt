package workbench.startup.l01.demo

import com.sun.net.httpserver.HttpServer
import java.io.IOException
import java.lang.management.ManagementFactory
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse.BodyHandlers
import java.nio.file.Path
import java.util.concurrent.CopyOnWriteArrayList
import kotlin.concurrent.thread

/** One start, in ms: the three clocks, and then the first and the second request alone. With -Xlog:class+load, also the class loads. */
class Start(val createVm: Double, val startedIn: Double, val first200: Double, val firstRequest: Double, val secondRequest: Double, val classes: Int)

const val TIMER = "workbench.startup.l01.demo.FirstRequestTimerKt"
val javaCommand: String get() = Path.of(System.getProperty("java.home"), "bin", "java").toString()

/** The client of the measurement has its own class, so the service never makes it. */
private object Outside {
    val client: HttpClient = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build()
}

/**
 * Starts the parcel service in a second JVM and reads three clocks: the line "Create VM" of the JVM, the line
 * "started in" of the service, and the time to the first 200 from outside. Arguments go to the second JVM as flags.
 */
fun main(args: Array<String>) {
    if (args.size > 1 && args[0] == "--serve") {
        serve(args[1].toInt())
        sayStarted()
        return
    }
    warmUpClient()
    val s = start(TIMER, args.toList())
    println("JDK ${Runtime.version()}, flags ${args.toList()}")
    println("  Create VM, from the JVM       %5.0f ms".format(s.createVm))
    println("  started in, from the service  %5.0f ms".format(s.startedIn))
    println("  first 200, from outside       %5.0f ms".format(s.first200))
    println("  the first request alone       %7.1f ms".format(s.firstRequest))
    println("  the second request alone      %7.1f ms".format(s.secondRequest))
}

/** One start of the service: launch it, ask every 2 ms until the first 200, and stop it. */
fun start(serviceClass: String, flags: List<String> = emptyList(), classPath: String = System.getProperty("java.class.path")): Start {
    val port = freePort()
    val cmd = listOf(javaCommand) + flags +
        listOf("-Xlog:startuptime", "-cp", classPath, serviceClass, "--serve", "$port")
    val track = trackRequest(port)

    val t0 = System.nanoTime()                                       // the outside clock starts before the process
    val service = ProcessBuilder(cmd).redirectErrorStream(true).start()
    val log = CopyOnWriteArrayList<String>()
    val reader = thread { service.inputReader().forEachLine(log::add) }
    var asked = System.nanoTime()
    while (!answers(track)) {
        check(service.isAlive) { "the service stopped: $log" }
        Thread.sleep(2)
        asked = System.nanoTime()
    }
    val t1 = System.nanoTime()
    answers(track)
    val t2 = System.nanoTime()
    while (service.isAlive && log.none { "started in " in it }) Thread.sleep(1)
    service.destroy()
    reader.join()
    fun number(before: String, after: String) =                      // the log gives seconds
        log.first { before in it }.substringAfter(before).substringBefore(after).toDouble() * 1000
    return Start(number("Create VM, ", " secs"), number("started in ", " s"),
        (t1 - t0) / 1e6, (t1 - asked) / 1e6, (t2 - t1) / 1e6, log.count { " source: " in it })
}

fun trackRequest(port: Int): HttpRequest = HttpRequest.newBuilder(URI.create("http://127.0.0.1:$port/track")).build()

/** The first customer of the day: true when the service answers 200. Refused only means "not up yet". */
fun answers(request: HttpRequest): Boolean = try {
    Outside.client.send(request, BodyHandlers.ofString()).statusCode() == 200
} catch (notUpYet: IOException) {
    false
}

/** Our own client must be warm, or the outside clock also counts the classes that the client loads. */
fun warmUpClient() {
    val port = freePort()
    val practice = serve(port)
    repeat(300) { answers(trackRequest(port)) }
    practice.stop(0)
    answers(trackRequest(port))                                      // refused: this path is warm now too
}

fun freePort(): Int = ServerSocket(0, 1, InetAddress.getLoopbackAddress()).use { it.localPort }

/** The service: one address that answers with the state of a parcel. */
fun serve(port: Int): HttpServer {
    val server = HttpServer.create(InetSocketAddress(InetAddress.getLoopbackAddress(), port), 0)
    server.createContext("/track") { exchange ->
        val body = """{"parcel":"PX-1042","status":"OUT_FOR_DELIVERY"}""".toByteArray()
        exchange.responseHeaders.add("Content-Type", "application/json")
        exchange.sendResponseHeaders(200, body.size.toLong())
        exchange.responseBody.write(body)
        exchange.close()
    }
    server.start()
    return server
}

/** The line that a framework prints at the end of its start: the time since the JVM started. */
fun sayStarted() = println("started in %.3f s".format(ManagementFactory.getRuntimeMXBean().uptime / 1000.0))

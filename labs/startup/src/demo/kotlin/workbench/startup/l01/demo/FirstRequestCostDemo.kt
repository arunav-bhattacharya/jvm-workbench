package workbench.startup.l01.demo

import java.util.concurrent.CopyOnWriteArrayList
import kotlin.concurrent.thread

/**
 * Starts the service with a log of its class loads, and waits until it is ready and quiet. Then it sends five requests,
 * and shows for each one the time and the number of classes that the service loaded for it.
 */
fun main() {
    warmUpClient()
    val port = freePort()
    val service = ProcessBuilder(javaCommand, "-Xlog:class+load", "-cp", System.getProperty("java.class.path"), TIMER, "--serve", "$port")
        .redirectErrorStream(true).start()
    val log = CopyOnWriteArrayList<String>()
    thread(isDaemon = true) { service.inputReader().forEachLine { if (" source: " in it) log += it } }
    Thread.sleep(1500)                                               // the service is ready, and nothing more loads

    println("ready: %,d classes loaded, and no request yet".format(log.size))
    for (i in 1..5) {
        val before = log.size
        val t0 = System.nanoTime()
        answers(trackRequest(port))
        val ms = (System.nanoTime() - t0) / 1e6
        Thread.sleep(200)                                            // the last lines of the log arrive
        println("request %d: %5.1f ms, %4d more classes".format(i, ms, log.size - before))
    }
    service.destroy()
}

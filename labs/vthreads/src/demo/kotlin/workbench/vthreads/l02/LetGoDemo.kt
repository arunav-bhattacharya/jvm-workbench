package workbench.vthreads.l02

import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.net.SocketTimeoutException
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.TimeUnit

/**
 * Which waits let go of the carrier? The scheduler gets one carrier and no spare one.
 * Virtual thread A waits for 200 ms in one of five ways. Virtual thread B starts 20 ms later
 * and records when it got the carrier. If A lets go, B runs at once. If A keeps the carrier, B waits.
 */
private const val WAIT_MS = 200

fun main() {
    // must be set before the first virtual thread starts
    System.setProperty("jdk.virtualThreadScheduler.parallelism", "1")
    System.setProperty("jdk.virtualThreadScheduler.maxPoolSize", "1")

    probe("Thread.sleep") { Thread.sleep(WAIT_MS.toLong()) }

    val empty = ArrayBlockingQueue<String>(1)
    probe("BlockingQueue.poll") { empty.poll(WAIT_MS.toLong(), TimeUnit.MILLISECONDS) }

    val lock = Any()
    probe("sleep in synchronized") {
        synchronized(lock) {
            Thread.sleep(WAIT_MS.toLong())
        }
    }

    ServerSocket(0, 1, InetAddress.getLoopbackAddress()).use { server ->
        Socket(server.inetAddress, server.localPort).use { client ->
            client.soTimeout = WAIT_MS
            probe("socket read") {
                try {
                    client.getInputStream().read()       // no data arrives, so the read waits 200 ms
                } catch (expected: SocketTimeoutException) {
                    // the wait is over
                }
            }
        }
    }

    probe("loop that calculates") {
        val end = System.nanoTime() + WAIT_MS * 1_000_000L
        while (System.nanoTime() < end) { }              // no blocking call in 200 ms
    }
}

private fun probe(name: String, wait: () -> Unit) {
    val a = Thread.ofVirtual().name("A").start { wait() }
    Thread.sleep(20)                                     // main is a platform thread: A is in its wait now
    val started = System.nanoTime()
    var ranAfterMs = 0L
    val b = Thread.ofVirtual().name("B").start { ranAfterMs = (System.nanoTime() - started) / 1_000_000 }
    a.join()
    b.join()
    println("%-22s A waits %d ms, B got the carrier after %3d ms".format(name, WAIT_MS, ranAfterMs))
}

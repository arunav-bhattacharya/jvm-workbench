package workbench.nio.l08

import java.io.IOException
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.util.concurrent.CountDownLatch

/**
 * N virtual threads, each blocked in Socket.read(). Which platform threads does the JVM have in that time,
 * and where does a blocked reader wait?
 * Args: [N, default 2000] [seconds to wait before the data arrives, default 0]
 */
fun main(args: Array<String>) {
    val n = args.getOrNull(0)?.toInt() ?: 2_000
    val holdSeconds = args.getOrNull(1)?.toInt() ?: 0
    println("java ${System.getProperty("java.version")}, os=${System.getProperty("os.name")}, " +
        "cpus=${Runtime.getRuntime().availableProcessors()}, pid=${ProcessHandle.current().pid()}")
    ServerSocket(0, 50, InetAddress.getLoopbackAddress()).use { server ->
        val done = CountDownLatch(n)
        val accepted = ArrayList<Socket>()
        val readers = ArrayList<Thread>()
        repeat(n) { i ->                                             // one connection after the other: the backlog stays small
            val s = Socket(InetAddress.getLoopbackAddress(), server.localPort)
            accepted.add(server.accept())
            readers.add(Thread.ofVirtual().name("reader-$i").start {
                try {
                    s.use { it.getInputStream().read() }             // blocks: the JDK parks this virtual thread
                } catch (e: IOException) {
                    e.printStackTrace()
                } finally {
                    done.countDown()
                }
            })
        }
        Thread.sleep(500)                                            // each reader is in read() now

        val platform = Thread.getAllStackTraces().keys               // platform threads only
            .groupingBy { it.name.replace(Regex("\\d+"), "N") }.eachCount().toSortedMap()
        println("$n virtual threads blocked in read(); platform threads: ${platform.values.sum()}")
        platform.forEach { (name, count) -> println("   $count x $name") }

        println("the stack of reader-0, state ${readers[0].state}:")
        val wanted = Regex(".*(VirtualThread\\.park|Poller\\.poll|NioSocketImpl\\.(park|implRead)|PollerDemo).*")
        var last = ""
        for (frame in readers[0].stackTrace) {
            val at = "${frame.className}.${frame.methodName}"
            if (at != last && wanted.matches(at)) println("   $at")
            last = at
        }
        if (holdSeconds > 0) {
            println("waiting $holdSeconds s: try jcmd ${ProcessHandle.current().pid()} Thread.vthread_pollers")
            Thread.sleep(holdSeconds * 1_000L)
        }

        val t0 = System.nanoTime()
        for (s in accepted) s.getOutputStream().write(1)             // data arrives: each reader continues
        done.await()
        println("wrote 1 byte to each socket: all %,d readers continued and ended in %d ms".format(n, (System.nanoTime() - t0) / 1_000_000))
        for (s in accepted) s.close()
    }
}

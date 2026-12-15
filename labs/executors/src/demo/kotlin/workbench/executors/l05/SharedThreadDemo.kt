package workbench.executors.l05

import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/** A heartbeat each 100 ms and one report of 450 ms on the same scheduler. Pass 2 for two threads. */
fun main(args: Array<String>) {
    val threads = args.firstOrNull()?.toInt() ?: 1
    val scheduler = Executors.newScheduledThreadPool(threads)
    val beats = CopyOnWriteArrayList<Long>()
    val t0 = System.nanoTime()

    scheduler.scheduleAtFixedRate({ beats.add((System.nanoTime() - t0) / 1_000_000) }, 0, 100, TimeUnit.MILLISECONDS)
    scheduler.schedule({
        val start = (System.nanoTime() - t0) / 1_000_000
        try { Thread.sleep(450) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
        println("report:     from $start to ${(System.nanoTime() - t0) / 1_000_000} ms")
    }, 150, TimeUnit.MILLISECONDS)

    Thread.sleep(950)
    scheduler.shutdownNow()
    val longest = beats.zipWithNext { a, b -> b - a }.maxOrNull() ?: 0
    println("threads:    $threads")
    println("heartbeats: $beats ms")
    println("longest time with no heartbeat: $longest ms")
}

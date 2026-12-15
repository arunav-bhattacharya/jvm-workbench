package workbench.executors.l05

import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/** A schedule of 100 ms where run 2 takes 250 ms. Default: fixed rate. Pass "delay" for fixed delay. */
fun main(args: Array<String>) {
    val delay = args.firstOrNull() == "delay"
    val scheduler = Executors.newSingleThreadScheduledExecutor()
    val starts = CopyOnWriteArrayList<Long>()              // the demo prints after the last run: a print costs time
    val sevenRuns = CountDownLatch(7)
    val t0 = System.nanoTime()
    val sync = Runnable {
        starts.add((System.nanoTime() - t0) / 1_000_000)
        val work = if (starts.size == 2) 250L else 10L     // run 2 is slow: the rate service took its time
        try { Thread.sleep(work) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
        sevenRuns.countDown()
    }
    val f = if (delay) scheduler.scheduleWithFixedDelay(sync, 0, 100, TimeUnit.MILLISECONDS)
            else scheduler.scheduleAtFixedRate(sync, 0, 100, TimeUnit.MILLISECONDS)
    sevenRuns.await()
    f.cancel(false)
    scheduler.shutdown()
    println(if (delay) "scheduleWithFixedDelay, 100 ms" else "scheduleAtFixedRate, 100 ms")
    for (n in 1..7) {
        println("run %d started at %4d ms, took %3d ms".format(n, starts[n - 1], if (n == 2) 250 else 10))
    }
}

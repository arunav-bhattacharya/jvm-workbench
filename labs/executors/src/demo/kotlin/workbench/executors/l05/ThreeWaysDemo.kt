package workbench.executors.l05

import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

private var t0 = 0L

private fun ms() = (System.nanoTime() - t0) / 1_000_000

/** A task that writes the time of its start, and then works for 40 ms. */
private fun task(starts: MutableList<Long>, fiveRuns: CountDownLatch) = Runnable {
    starts.add(ms())
    try { Thread.sleep(40) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
    fiveRuns.countDown()
}

/** One task that runs one time, one at a fixed rate and one with a fixed delay. Each run takes 40 ms. */
fun main() {
    val scheduler = Executors.newScheduledThreadPool(3)   // a thread for each task
    val once = CopyOnWriteArrayList<Long>()
    val rate = CopyOnWriteArrayList<Long>()
    val delay = CopyOnWriteArrayList<Long>()
    val rateRuns = CountDownLatch(5)
    val delayRuns = CountDownLatch(5)

    t0 = System.nanoTime()
    scheduler.schedule(task(once, CountDownLatch(1)), 250, TimeUnit.MILLISECONDS)
    val r = scheduler.scheduleAtFixedRate(task(rate, rateRuns), 0, 100, TimeUnit.MILLISECONDS)
    val d = scheduler.scheduleWithFixedDelay(task(delay, delayRuns), 0, 100, TimeUnit.MILLISECONDS)

    rateRuns.await()
    r.cancel(false)
    delayRuns.await()
    d.cancel(false)
    scheduler.shutdown()
    println("schedule, after 250 ms:           started at $once ms")
    println("scheduleAtFixedRate, 100 ms:      started at ${rate.subList(0, 5)} ms")
    println("scheduleWithFixedDelay, 100 ms:   started at ${delay.subList(0, 5)} ms")
}

package workbench.executors.l05

import java.util.concurrent.ScheduledThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

private fun cancelOne(removeOnCancel: Boolean) {
    val scheduler = ScheduledThreadPoolExecutor(1)
    scheduler.removeOnCancelPolicy = removeOnCancel
    val drop = scheduler.schedule({}, 15, TimeUnit.MINUTES)   // drop a reservation
    drop.cancel(false)
    println("cancel, removeOnCancel=$removeOnCancel: tasks in the queue = ${scheduler.queue.size}")
    scheduler.shutdownNow()
}

private fun stop(now: Boolean) {
    val scheduler = ScheduledThreadPoolExecutor(1)
    val beats = AtomicInteger()
    val t0 = System.nanoTime()
    var onceAt = -1L
    scheduler.scheduleAtFixedRate({ beats.incrementAndGet() }, 0, 100, TimeUnit.MILLISECONDS)
    scheduler.schedule({ onceAt = (System.nanoTime() - t0) / 1_000_000 }, 300, TimeUnit.MILLISECONDS)

    Thread.sleep(150)
    val before = beats.get()
    if (now) {
        val returned = scheduler.shutdownNow()
        println("shutdownNow() at 150 ms: it returned ${returned.size} tasks")
    } else {
        scheduler.shutdown()
        println("shutdown() at 150 ms")
    }
    val ended = scheduler.awaitTermination(2, TimeUnit.SECONDS)
    val endedAt = (System.nanoTime() - t0) / 1_000_000
    println("  repeating task: $before runs before, ${beats.get() - before} runs after")
    println("  one-time task, due at 300 ms: " + if (onceAt < 0) "did not run" else "ran at $onceAt ms")
    println("  awaitTermination returned $ended at $endedAt ms")
}

/** What stays in a scheduler after cancel(), after shutdown() and after shutdownNow(). */
fun main() {
    cancelOne(false)
    cancelOne(true)
    stop(false)
    stop(true)
}

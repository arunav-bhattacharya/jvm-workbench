package workbench.executors.l04

import java.util.concurrent.Executors

@Volatile private var sink = 0L          // keeps each result, so the JIT cannot skip the work
@Volatile private var cancelledAt = 0L   // the time of the cancel, for the report of each task

// one slice of CPU work: 400 slices take about 0.7 seconds on the test Mac
private fun slice(start: Long): Long {
    var x = start
    for (i in 0 until 2_000_000) x = x * 31 + i
    return x
}

private fun sinceCancel() = (System.nanoTime() - cancelledAt) / 1_000_000

/** cancel(true) on three tasks: one that sleeps, one that reads the flag, one that never reads it. */
fun main() {
    Executors.newFixedThreadPool(3).use { pool ->
        val sleeper = pool.submit {
            try {
                Thread.sleep(5_000)
                println("sleeper: woke up after 5 seconds")
            } catch (e: InterruptedException) {
                println("sleeper: InterruptedException, stopped ${sinceCancel()} ms after the cancel")
            }
        }
        val checker = pool.submit {
            var x = 0L
            for (s in 0 until 400) {
                if (Thread.currentThread().isInterrupted) {
                    println("checker: saw the flag after $s slices, stopped ${sinceCancel()} ms after the cancel")
                    return@submit
                }
                x = slice(x)
            }
            sink = x
            println("checker: ended all 400 slices")
        }
        val ignorer = pool.submit {
            var x = 0L
            repeat(400) { x = slice(x) }                // never reads the flag
            sink = x
            println("ignorer: ended all 400 slices, ${sinceCancel()} ms after the cancel")
        }

        Thread.sleep(100)
        cancelledAt = System.nanoTime()
        listOf(sleeper, checker, ignorer).forEach { it.cancel(true) }
        println("main:    after cancel(true): isCancelled=%b/%b/%b isDone=%b/%b/%b".format(
            sleeper.isCancelled, checker.isCancelled, ignorer.isCancelled,
            sleeper.isDone, checker.isDone, ignorer.isDone))
    }   // close() waits: the ignorer still computes
    println("main:    pool closed ${sinceCancel()} ms after the cancel")
}

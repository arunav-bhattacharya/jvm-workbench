package workbench.executors.l04

import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/** A poller that swallows InterruptedException does not stop on shutdownNow(). Pass "fix" to set the flag again. */
fun main(args: Array<String>) {
    val fix = args.firstOrNull() == "fix"
    val polls = AtomicInteger()
    // a daemon thread, so that the JVM can end while the poller still runs
    val pool = Executors.newSingleThreadExecutor { r -> Thread(r, "poller").apply { isDaemon = true } }
    pool.execute {
        while (!Thread.currentThread().isInterrupted) {
            polls.incrementAndGet()                            // ask the bank for new lines
            try {
                Thread.sleep(50)
            } catch (e: InterruptedException) {
                println("poller: caught InterruptedException, flag is ${Thread.currentThread().isInterrupted}")
                if (fix) Thread.currentThread().interrupt()    // set the flag again
            }
        }
        println("poller: the loop read the flag, and stopped")
    }

    Thread.sleep(220)
    val before = polls.get()
    println("main:   shutdownNow() after $before polls")
    val t0 = System.nanoTime()
    pool.shutdownNow()
    val ended = pool.awaitTermination(1, TimeUnit.SECONDS)
    val ms = (System.nanoTime() - t0) / 1_000_000
    println("main:   awaitTermination(1 s) returned $ended after $ms ms, with ${polls.get() - before} polls after the stop request")
}

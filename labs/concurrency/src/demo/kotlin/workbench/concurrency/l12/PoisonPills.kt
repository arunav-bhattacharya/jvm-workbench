package workbench.concurrency.l12

import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Closing time in the kitchen: two waiters (producers), three cooks (consumers), one rail with room for 4 tickets.
// As is: one pill for each cook, after the last waiter ended.
// -Pargs=onepill : one pill for the three cooks.
// -Pargs=early   : three pills, put while the waiters still work.
private val PILL = String(charArrayOf('P', 'I', 'L', 'L'))      // a new object: compared by identity

private fun waiting(threads: List<Thread>, call: String): String {
    val alive = threads.filter { it.isAlive }
    return "${alive.size}" + if (alive.isEmpty()) "" else " (${alive.first().state} in $call)"
}

fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "pills"
    val rail = ArrayBlockingQueue<String>(4)
    val cooked = AtomicInteger()
    val cooks = List(3) { c ->
        thread(isDaemon = true, name = "cook-$c") {
            var done = 0
            while (true) {
                val ticket = rail.take()                       // waits while the rail is empty
                if (ticket === PILL) break                     // this cook stops; the others go on
                done++
                cooked.incrementAndGet()
            }
            println("${Thread.currentThread().name} got its pill after $done orders")
        }
    }
    val waiters = List(2) { me ->
        thread(isDaemon = true, name = "waiter-$me") {
            repeat(1_000) { i -> rail.put("order-$me-$i") }    // waits while the rail is full
        }
    }
    if (mode == "early") {
        repeat(cooks.size) { rail.put(PILL) }                  // too early: the waiters still work
        waiters.forEach { it.join(1_000) }
    } else {
        waiters.forEach { it.join() }                          // 1. each waiter ended...
        repeat(if (mode == "onepill") 1 else cooks.size) { rail.put(PILL) }   // 2. ...then the pills
    }
    cooks.forEach { it.join(1_000) }
    println("orders cooked: %,d of 2,000".format(cooked.get()))
    println("cooks still waiting: " + waiting(cooks, "take"))
    println("waiters still waiting: " + waiting(waiters, "put"))
}

package workbench.concurrency.l10

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

// A shop loads three lists on three threads, and opens its doors when all three lists are in.
//   no argument:    the door thread waits at a CountDownLatch of 3
//   -Pargs=sleep:   the door thread sleeps 250 ms, and then it opens the doors
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "latch"
    val lists = listOf("price list" to 200L, "stock counts" to 400L, "today's offers" to 300L)
    val loaded = CountDownLatch(lists.size)
    val t0 = System.nanoTime()

    for ((i, list) in lists.withIndex()) {
        val (name, ms) = list
        thread(isDaemon = true, name = "load-$i") {
            try {
                Thread.sleep(ms)                                       // the load
                println("%5d ms  %s loaded".format((System.nanoTime() - t0) / 1_000_000, name))
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
            } finally {
                loaded.countDown()                                     // one event: this list is in
            }
        }
    }

    if (mode == "sleep") {                                             // a guess: "250 ms is enough"
        Thread.sleep(250)
        println("%5d ms  doors open after a sleep of 250 ms, lists not loaded: %d"
            .format((System.nanoTime() - t0) / 1_000_000, loaded.count))
        return
    }

    val ready = loaded.await(2, TimeUnit.SECONDS)                      // wait for three events, 2 s at most
    println("%5d ms  doors open, ready=%s, lists not loaded: %d"
        .format((System.nanoTime() - t0) / 1_000_000, ready, loaded.count))

    // the latch stays open: one more countDown() changes nothing, and await() returns at once
    loaded.countDown()
    val t1 = System.nanoTime()
    loaded.await()
    println("after one more countDown(): count=${loaded.count}, a second await() took ${(System.nanoTime() - t1) / 1_000_000} ms")
}

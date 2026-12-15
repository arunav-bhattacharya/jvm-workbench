package workbench.concurrency.l12

import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Three ways to stop three cooks after the last waiter ended. Two waiters put 100 orders each on a rail
// with room for 50 tickets, and a cook needs 2 ms for one order. Each line gives the orders that were cooked,
// the tickets that stayed on the rail, and the time from the end of the last waiter to the end of the last cook.
private val PILL = String(charArrayOf('P', 'I', 'L', 'L'))
@Volatile private var closed = false

private fun run(mode: String) {
    closed = false
    val rail = ArrayBlockingQueue<String>(50)
    val cooked = AtomicInteger()
    val poll = mode.startsWith("poll")
    val cooks = List(3) {
        thread {
            try {
                while (true) {
                    val ticket = if (poll) rail.poll(1, TimeUnit.SECONDS) else rail.take()
                    if (ticket == null) {                      // poll: no ticket came for 1 second
                        if (closed) break
                        continue
                    }
                    if (ticket === PILL) break
                    Thread.sleep(2)                            // cook the order
                    cooked.incrementAndGet()
                }
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()             // interrupt: stop now
            }
        }
    }
    val waiters = List(2) { me ->
        thread {
            try {
                repeat(100) { i -> rail.put("order-$me-$i") }
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
            }
        }
    }
    waiters.forEach { it.join() }                              // the last order is on the rail
    val t0 = System.nanoTime()
    when {
        mode.startsWith("interrupt") -> cooks.forEach { it.interrupt() }
        poll -> closed = true
        else -> cooks.forEach { _ -> rail.put(PILL) }
    }
    cooks.forEach { it.join() }
    val ms = (System.nanoTime() - t0) / 1_000_000
    println("%s: %d of 200 orders cooked, %d tickets left on the rail, cooks ended after %,d ms"
        .format(mode, cooked.get(), rail.size, ms))
}

fun main() {
    run("interrupt the cooks   ")
    run("poll(1 s) and a flag  ")
    run("one pill for each cook")
}

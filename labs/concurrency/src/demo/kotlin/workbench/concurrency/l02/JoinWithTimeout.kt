package workbench.concurrency.l02

import java.time.Duration
import kotlin.concurrent.thread

// join(timeout) stops the wait at its limit; join() waits for the end and makes the result visible.
private var priceCents = 0L                        // plain field: join() is what makes the write visible

fun main(args: Array<String>) {
    val limitMillis = args.firstOrNull()?.toLong() ?: 100L
    val t0 = System.nanoTime()
    fun ms() = (System.nanoTime() - t0) / 1_000_000
    val fetch = thread(name = "price-fetch") {
        try {
            Thread.sleep(500)                      // stands for a slow web service that replies after 500 ms
        } catch (e: InterruptedException) {
            Thread.currentThread().interrupt()
        }
        priceCents = 10_842
    }

    val ended = fetch.join(Duration.ofMillis(limitMillis))   // JDK 19+: true if the thread ended
    println("%4d ms: join(%d ms) returned: ended=%b, alive=%b, price=%d".format(ms(), limitMillis, ended, fetch.isAlive, priceCents))

    fetch.join()                                   // no limit: wait for the end
    println("%4d ms: join() returned:        alive=%b, price=%d".format(ms(), fetch.isAlive, priceCents))
}

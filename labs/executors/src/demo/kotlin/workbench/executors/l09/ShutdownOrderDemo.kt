package workbench.executors.l09

import java.util.concurrent.Executors
import java.util.concurrent.RejectedExecutionException
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

private val T0 = System.nanoTime()

private fun log(line: String) = println("%5d ms  %s".format((System.nanoTime() - T0) / 1_000_000, line))

/**
 * A kitchen pool cooks dishes of 200 ms and gives each dish to a billing pool. Then the program stops.
 * Args: [right|wrong|limit]. right: the kitchen first. wrong: the billing first. limit: 8 dishes and a limit of 500 ms.
 */
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "right"
    val dishes = if (mode == "limit") 8 else 6
    val limitMs = if (mode == "limit") 500L else 2_000L
    val cooked = AtomicInteger()
    val billed = AtomicInteger()
    val notBilled = AtomicInteger()
    val interrupted = AtomicInteger()
    val kitchen = Executors.newFixedThreadPool(2, Thread.ofPlatform().name("kitchen-", 0).factory())
    val billing = Executors.newFixedThreadPool(1, Thread.ofPlatform().name("billing-", 0).factory())

    repeat(dishes) {                                                      // the intake: it ends before the stop
        kitchen.execute {
            try {
                Thread.sleep(200)                                         // cook the dish
            } catch (e: InterruptedException) {
                interrupted.incrementAndGet()                             // shutdownNow() came: the dish is not done
                return@execute
            }
            cooked.incrementAndGet()
            try {
                billing.execute { billed.incrementAndGet() }              // put the dish on the bill
            } catch (e: RejectedExecutionException) {
                notBilled.incrementAndGet()                               // the billing pool is closed
            }
        }
    }

    log("stop: $dishes dishes in the kitchen, one limit of $limitMs ms for the two pools")
    val deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(limitMs)
    val order = if (mode == "wrong") listOf("billing", "kitchen") else listOf("kitchen", "billing")
    for (name in order) {
        val pool = if (name == "kitchen") kitchen else billing
        pool.shutdown()                                                   // no new task; the tasks in the queue still run
        val left = maxOf(0L, deadline - System.nanoTime())
        if (pool.awaitTermination(left, TimeUnit.NANOSECONDS)) {
            log("$name is closed")
        } else {
            val neverStarted = pool.shutdownNow()                         // interrupt the tasks that run
            log("$name: the time is over, shutdownNow() returned ${neverStarted.size} tasks that never started")
        }
    }
    kitchen.awaitTermination(1, TimeUnit.SECONDS)                         // the interrupted tasks end
    billing.awaitTermination(1, TimeUnit.SECONDS)
    log("cooked $cooked, billed $billed, cooked and not billed $notBilled, interrupted $interrupted")
}

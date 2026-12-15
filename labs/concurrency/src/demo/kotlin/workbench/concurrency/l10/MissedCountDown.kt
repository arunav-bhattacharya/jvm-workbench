package workbench.concurrency.l10

import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

// Three loaders and a latch of 3. The load of the stock counts fails with an exception after 400 ms.
//   no argument:      countDown() is the line after the load, so the failed loader does not count down
//   -Pargs=finally:   countDown() is in a finally block, so each loader counts down
private fun load(name: String, ms: Long) {
    Thread.sleep(ms)                                                   // the load
    if (name == "stock counts") throw IllegalStateException("stock file not found")
}

fun main(args: Array<String>) {
    val inFinally = args.firstOrNull() == "finally"
    val lists = listOf("price list" to 200L, "stock counts" to 400L, "today's offers" to 300L)
    val loaded = CountDownLatch(lists.size)
    val failed = CopyOnWriteArrayList<String>()
    val t0 = System.nanoTime()

    for ((i, list) in lists.withIndex()) {
        val (name, ms) = list
        thread(isDaemon = true, name = "load-$i") {
            try {
                if (inFinally) {
                    try {
                        load(name, ms)
                    } finally {
                        loaded.countDown()                             // runs after a failure too
                    }
                } else {
                    load(name, ms)
                    loaded.countDown()                                 // a failed load does not get here
                }
            } catch (e: Exception) {
                failed.add(name)                                       // keep the failure for the door thread
            }
        }
    }

    val ready = loaded.await(2, TimeUnit.SECONDS)                      // 2 s at most
    println("%5d ms  await returned %s, count=%d, failed=%s"
        .format((System.nanoTime() - t0) / 1_000_000, ready, loaded.count, failed))
}

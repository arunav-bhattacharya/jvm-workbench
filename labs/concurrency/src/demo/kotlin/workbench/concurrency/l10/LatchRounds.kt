package workbench.concurrency.l10

import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

// Three till threads add up three days, with ONE CountDownLatch of 3 for all three days.
// The latch opens on day 1 and stays open, so till-0 closes day 2 and day 3 before the other tills are done.
fun main() {
    val sales = LongArray(3)                                           // one slot for each till
    val workMs = longArrayOf(20, 150, 200)                             // till-0 is the fastest
    val endOfDay = CountDownLatch(3)
    val t0 = System.nanoTime()

    val tills = List(3) { me ->
        thread(name = "till-$me") {
            for (d in 1..3) {
                Thread.sleep(workMs[me])                               // add up the till
                sales[me] = 1_000L * d * (me + 1)
                endOfDay.countDown()
                endOfDay.await()                                       // from day 2 on, this returns at once
                if (me == 0) {
                    println("%5d ms  day %d closed by till-0: sales %,d (correct: %,d)"
                        .format((System.nanoTime() - t0) / 1_000_000, d, sales.sum(), 6_000L * d))
                }
            }
        }
    }
    tills.forEach { it.join() }
}

package workbench.concurrency.l10

import java.util.concurrent.BrokenBarrierException
import java.util.concurrent.CyclicBarrier
import java.util.concurrent.TimeUnit
import java.util.concurrent.TimeoutException
import kotlin.concurrent.thread

// Three till threads add up three days, and meet at one CyclicBarrier at the end of each day.
// On day 4, till-2 does not come, and the other two tills wait 300 ms at most. Then main tries the broken barrier.
private val T0 = System.nanoTime()
private fun ms() = (System.nanoTime() - T0) / 1_000_000

fun main() {
    val sales = LongArray(3)                                           // one slot for each till
    val workMs = longArrayOf(20, 150, 200)                             // till-2 is the slowest
    var day = 0
    val endOfDay = CyclicBarrier(3) {                                  // the barrier action: one time for each day
        println("%5d ms  day %d closed by %s: sales %,d".format(ms(), ++day, Thread.currentThread().name, sales.sum()))
    }

    val tills = List(3) { me ->
        thread(name = "till-$me") {
            val name = Thread.currentThread().name
            try {
                for (d in 1..3) {
                    Thread.sleep(workMs[me])                           // add up the till
                    sales[me] = 1_000L * d * (me + 1)
                    endOfDay.await()                                   // wait for the other two tills
                }
                if (me == 2) return@thread                             // day 4: till-2 does not come
                endOfDay.await(300, TimeUnit.MILLISECONDS)
            } catch (e: TimeoutException) {
                println("%5d ms  %s: TimeoutException".format(ms(), name))
            } catch (e: BrokenBarrierException) {
                println("%5d ms  %s: BrokenBarrierException".format(ms(), name))
            }
        }
    }
    tills.forEach { it.join() }
    println("isBroken: ${endOfDay.isBroken}")
    try {
        endOfDay.await()                                               // a broken barrier does not wait
    } catch (e: BrokenBarrierException) {
        println("a later await(): BrokenBarrierException")
    }
    endOfDay.reset()
    println("after reset(), isBroken: ${endOfDay.isBroken}")
}

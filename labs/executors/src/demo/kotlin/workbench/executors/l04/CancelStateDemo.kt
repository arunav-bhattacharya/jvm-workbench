package workbench.executors.l04

import java.util.concurrent.CancellationException
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors

private fun scenario(mayInterrupt: Boolean) {
    var workEnded = false
    var queuedRan = false
    println("cancel($mayInterrupt)")
    Executors.newFixedThreadPool(1).use { pool ->   // one thread: the third task waits in the queue
        val ended = pool.submit<String> { "APPROVED" }
        ended.get()
        val started = CountDownLatch(1)
        val running = pool.submit<String> {
            started.countDown()
            Thread.sleep(300)                       // the call to the bank
            workEnded = true                        // the card is charged
            "APPROVED"
        }
        val queued = pool.submit { queuedRan = true }
        started.await()

        println("  task that ended:    returned ${ended.cancel(mayInterrupt)}, state ${ended.state()}")
        println("  task in the queue:  returned ${queued.cancel(mayInterrupt)}, state ${queued.state()}")
        println("  task that runs:     returned ${running.cancel(mayInterrupt)}, state ${running.state()}")
        try {
            running.get()
        } catch (e: CancellationException) {
            println("  get() on the task that runs: CancellationException")
        }
    }   // close() waits for the task that runs
    println("  after close(): the task that ran ended its work = $workEnded, the task in the queue ran = $queuedRan")
}

/** cancel(false) and cancel(true) on a task that ended, a task in the queue, and a task that runs. */
fun main() {
    scenario(false)
    scenario(true)
}

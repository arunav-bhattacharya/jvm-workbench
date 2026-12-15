package workbench.executors.l04

import java.io.IOException
import java.util.concurrent.CountDownLatch
import java.util.concurrent.ExecutionException
import java.util.concurrent.Executors

private fun call(read: () -> Any?): String =
    try {
        read().toString()
    } catch (e: IllegalStateException) {
        "throws IllegalStateException: ${e.message}"
    }

/** state(), resultNow() and exceptionNow() on one Future in each of the four states. */
fun main() {
    Executors.newFixedThreadPool(4).use { pool ->
        val hold = CountDownLatch(1)
        val running = pool.submit<String> { hold.await(); "LATE" }
        val success = pool.submit<String> { "APPROVED" }
        val failed = pool.submit<String> { throw IOException("bank is down") }
        val cancelled = pool.submit<String> { Thread.sleep(5_000); "NEVER" }
        Thread.sleep(100)
        cancelled.cancel(true)

        for (f in listOf(running, success, failed, cancelled)) {
            println(f.state())
            println("  resultNow():    " + call { f.resultNow() })
            println("  exceptionNow(): " + call { f.exceptionNow() })
        }
        try {
            failed.get()
        } catch (e: ExecutionException) {
            println("get() on the failed task: ExecutionException, cause: ${e.cause}")
        }
        hold.countDown()
    }
}

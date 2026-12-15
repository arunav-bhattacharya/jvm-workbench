package workbench.vthreads.l06

import java.util.concurrent.Callable
import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.TimeUnit

/**
 * The database has a slow day: a query takes 50 ms. 300 quote requests arrive at once, one virtual
 * thread each. A Semaphore of 10 permits is in front of the database. The demo runs the burst two
 * times: the request waits for a permit with no limit, and then for 200 ms at most.
 *
 * Args: the number of requests (default 300), the deadline in ms (default 200).
 */
private const val QUERY_MS = 50L
private const val RATE_CALL_MS = 100L

/** One request. Returns its time in ms, or the same number as a negative value for a "busy" answer. */
private fun handle(dbPermits: Semaphore, deadlineMs: Long): Long {
    val start = System.nanoTime()
    if (deadlineMs < 0) {
        dbPermits.acquire()                                              // waits as long as necessary
    } else if (!dbPermits.tryAcquire(deadlineMs, TimeUnit.MILLISECONDS)) {
        return -(System.nanoTime() - start) / 1_000_000                  // the answer "busy, try again"
    }
    try {
        Thread.sleep(QUERY_MS)                                           // the query
    } finally {
        dbPermits.release()
    }
    Thread.sleep(RATE_CALL_MS)                                           // the call to the exchange-rate service
    return (System.nanoTime() - start) / 1_000_000
}

private fun run(label: String, requests: Int, deadlineMs: Long) {
    val dbPermits = Semaphore(10, true)
    var ok = 0
    var busy = 0
    var slowestOk = 0L
    var slowestBusy = 0L
    Executors.newVirtualThreadPerTaskExecutor().use { perRequest ->
        val answers = List(requests) { perRequest.submit(Callable { handle(dbPermits, deadlineMs) }) }
        for (answer in answers) {
            val ms = answer.get()
            if (ms >= 0) {
                ok++
                slowestOk = maxOf(slowestOk, ms)
            } else {
                busy++
                slowestBusy = maxOf(slowestBusy, -ms)
            }
        }
    }
    println("%-22s ok %3d, slowest %,5d ms   busy %3d, slowest %,4d ms"
        .format(label, ok, slowestOk, busy, slowestBusy))
}

fun main(args: Array<String>) {
    val requests = if (args.isNotEmpty()) args[0].toInt() else 300
    val deadlineMs = if (args.size > 1) args[1].toLong() else 200L
    run("acquire()", requests, -1)
    run("tryAcquire($deadlineMs ms)", requests, deadlineMs)
}

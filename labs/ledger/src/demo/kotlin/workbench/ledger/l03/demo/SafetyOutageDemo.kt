package workbench.ledger.l03.demo

import java.util.concurrent.Callable
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ExecutionException
import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.ThreadLocalRandom
import java.util.concurrent.TimeUnit
import java.util.concurrent.TimeoutException
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.LongAdder

private const val BUDGET_NANOS = 300_000_000L        // every request answers within 300 ms
private const val SMALL_AMOUNT_CENTS = 5_000L        // the small-amount rule: up to 50.00 is let through
private val permits = Semaphore(20)                  // the safety bulkhead
private val inFlight = AtomicInteger()
private val mostInFlight = AtomicInteger()
private val verdicts = ConcurrentHashMap<String, LongAdder>()
private val slowestMs = AtomicLong()
private val gotPermit = LongAdder()                  // safety calls that got a permit
private var cancelAtDeadline = true
private var startNanos = 0L
private var slowForMs = 0L                           // the safety service is slow for the first slowForMs

// the safety call, on its own virtual thread: a permit first, then the remote call
private fun safetyCall(deadline: Long): Boolean {
    if (!permits.tryAcquire(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)) throw TimeoutException("no permit")
    try {
        gotPermit.increment()
        mostInFlight.accumulateAndGet(inFlight.incrementAndGet(), ::maxOf)
        try {
            val slow = (System.nanoTime() - startNanos) / 1_000_000 < slowForMs
            Thread.sleep(if (slow) 2_000 else 20)    // the safety service; an interrupt ends it early
        } finally {
            inFlight.decrementAndGet()
        }
        return true
    } finally {
        permits.release()
    }
}

private fun screen(cents: Long): String {
    val deadline = System.nanoTime() + BUDGET_NANOS
    val perCall = Executors.newVirtualThreadPerTaskExecutor()
    val call = perCall.submit(Callable { safetyCall(deadline) })
    return try {
        if (call.get(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)) "approved" else "declined"
    } catch (e: TimeoutException) {                  // our deadline passed first
        if (cancelAtDeadline) call.cancel(true)      // interrupt the call: it holds a permit
        fallback(cents)
    } catch (e: ExecutionException) {                // no permit before the deadline
        fallback(cents)
    } finally {
        if (cancelAtDeadline) perCall.close()        // wait until the thread of the call has ended
        else perCall.shutdown()                      // "nocancel": the call runs on, with its permit
    }
}

private fun fallback(cents: Long) = if (cents <= SMALL_AMOUNT_CENTS) "let through" else "timed out"

/**
 * 400 requests a second for 3 seconds, each on its own virtual thread. Pass "outage" to slow the
 * safety service to 2 s, or "recover" to slow it for the first second only. A second argument
 * "nocancel" leaves out the interrupt at the deadline.
 */
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "normal"
    slowForMs = when (mode) { "outage" -> 1_000_000L; "recover" -> 1_000L; else -> 0L }
    startNanos = System.nanoTime()
    cancelAtDeadline = args.getOrNull(1) != "nocancel"
    Executors.newVirtualThreadPerTaskExecutor().use { perRequest ->
        repeat(300) {                                // 300 rounds of 4 requests, 10 ms apart
            repeat(4) {
                val cents = 1 + ThreadLocalRandom.current().nextLong(20_000)
                perRequest.execute {
                    val t0 = System.nanoTime()
                    verdicts.computeIfAbsent(screen(cents)) { LongAdder() }.increment()
                    slowestMs.accumulateAndGet((System.nanoTime() - t0) / 1_000_000, ::maxOf)
                }
            }
            Thread.sleep(10)
        }
    }
    val service = when (mode) { "outage" -> "2000 ms"; "recover" -> "2000 ms in the first second, then 20 ms"; else -> "20 ms" }
    println("safety service takes $service${if (cancelAtDeadline) "" else ", no interrupt at the deadline"}: ${verdicts.toSortedMap()}")
    println("most safety calls in flight: ${mostInFlight.get()}, slowest reply: ${slowestMs.get()} ms")
    println("safety calls that got a permit: %,d of 1,200".format(gotPermit.sum()))
}

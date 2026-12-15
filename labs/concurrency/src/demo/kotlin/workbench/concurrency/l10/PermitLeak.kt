package workbench.concurrency.l10

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// A Semaphore of 5 permits. 5 calls hold the permits, and 3 more callers wait. The 3 callers are cancelled
// with interrupt() while they wait. Then 20 new calls run.
//   no argument:    acquire() is in the try block, so the finally block releases a permit that the caller did not take
//   -Pargs=fixed:   acquire() is before the try block
private val bank = Semaphore(5)
private var fixed = false

private fun call(work: () -> Unit) {
    if (fixed) {
        bank.acquire()                                                 // an interrupt here releases nothing
        try { work() } finally { bank.release() }
    } else {
        try {
            bank.acquire()                                             // an interrupt here goes to the finally block
            work()
        } finally {
            bank.release()
        }
    }
}

private fun sleep(ms: Long) {
    try { Thread.sleep(ms) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
}

private fun start(work: () -> Unit) = thread {
    try { call(work) } catch (e: InterruptedException) { /* the caller was cancelled */ }
}

fun main(args: Array<String>) {
    fixed = args.firstOrNull() == "fixed"
    println("permits at the start: ${bank.availablePermits()}")

    val inside = CountDownLatch(5)
    val done = CountDownLatch(1)
    val holders = List(5) {
        start {
            inside.countDown()
            try { done.await() } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
        }
    }
    inside.await()                                                     // 5 calls hold the 5 permits

    val waiters = List(3) { start { } }
    while (bank.queueLength < 3) Thread.onSpinWait()                   // the 3 callers wait in acquire()
    waiters.forEach { it.interrupt() }                                 // cancel them
    waiters.forEach { it.join() }
    done.countDown()
    holders.forEach { it.join() }
    println("permits after 3 cancelled callers: ${bank.availablePermits()}")

    val inFlight = AtomicInteger()
    val peak = AtomicInteger()
    val calls = List(20) {
        start {
            peak.accumulateAndGet(inFlight.incrementAndGet(), Math::max)
            sleep(120)                                                 // the call to the bank
            inFlight.decrementAndGet()
        }
    }
    calls.forEach { it.join() }
    println("20 new calls, most calls at one time: ${peak.get()}")

    val stray = Semaphore(5)
    stray.release()                                                    // this thread took no permit
    println("new Semaphore(5), then one release() with no acquire(): ${stray.availablePermits()} permits")
}

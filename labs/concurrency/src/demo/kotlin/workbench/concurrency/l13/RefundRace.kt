package workbench.concurrency.l13

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread

// The refund desk: the refunds for one sale of 10,000 cents must not add up to more than 10,000 cents.
// A ledger that checks and then writes in two steps is tested in the usual way and with a stress test.
// Then the stress test runs on a ledger that checks and writes in one compute() call.
private interface Ledger { fun refund(cents: Long): Boolean }

// Check, then act: two threads can read the same total, and the two refunds are approved.
private class CheckThenAct : Ledger {
    val refunded = ConcurrentHashMap<String, Long>()
    override fun refund(cents: Long): Boolean {
        val already = refunded.getOrDefault("sale-1", 0L)           // read
        if (already + cents > 10_000) return false                  // check
        repeat(200) { Thread.onSpinWait() }                         // write the audit line
        refunded["sale-1"] = already + cents                        // act
        return true
    }
}

// The check and the write in one compute() call: atomic for this sale.
private class OneStep : Ledger {
    val refunded = ConcurrentHashMap<String, Long>()
    override fun refund(cents: Long): Boolean {
        var approved = false
        refunded.compute("sale-1") { _, already ->
            val done = already ?: 0L
            if (done + cents > 10_000) already else { approved = true; done + cents }
        }
        return approved
    }
}

// One round: the threads start together if latch is true. Returns the cents that were approved.
private fun round(ledger: Ledger, threads: Int, perThread: Int, cents: Long, latch: Boolean): Long {
    val approved = AtomicLong()
    val go = CountDownLatch(if (latch) 1 else 0)
    val ts = List(threads) {
        thread {
            go.await()
            repeat(perThread) { if (ledger.refund(cents)) approved.addAndGet(cents) }
        }
    }
    go.countDown()
    ts.forEach { it.join() }
    return approved.get()
}

private fun test(name: String, fresh: () -> Ledger, threads: Int, perThread: Int, cents: Long, latch: Boolean) {
    var failed = 0
    var most = 0L
    repeat(20) {
        val approved = round(fresh(), threads, perThread, cents, latch)
        if (approved > 10_000) failed++                             // the invariant
        most = maxOf(most, approved)
    }
    println("%s: failed %d of 20 rounds, most refunded: %,d of 10,000 cents".format(name, failed, most))
}

fun main() {
    test("check-then-act, usual test  (2 threads x 1 refund of 6,000 cents)", ::CheckThenAct, 2, 1, 6_000, false)
    test("check-then-act, stress test (8 threads x 2,000 refunds of 1 cent)", ::CheckThenAct, 8, 2_000, 1, true)
    test("one compute(),  stress test (8 threads x 2,000 refunds of 1 cent)", ::OneStep, 8, 2_000, 1, true)
}

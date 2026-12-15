package workbench.concurrency.l08

import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread

// An account holds 100. Two threads each try to withdraw 80 at the same time.
// 200,000 rounds with get() and then addAndGet(), then 200,000 rounds with the check in a compare-and-set loop.
private val balance = AtomicLong()
@Volatile private var round = 0                           // a new number starts a round; -1 stops the threads
private val done = AtomicInteger()

private fun withdrawTwoCalls(amount: Long): Boolean {
    if (balance.get() >= amount) {                        // check: one atomic call
        balance.addAndGet(-amount)                        // act: a second atomic call
        return true
    }
    return false
}

private fun withdrawCas(amount: Long): Boolean {
    while (true) {
        val seen = balance.get()                          // 1. read
        if (seen < amount) return false                   // 2. decide with that value
        if (balance.compareAndSet(seen, seen - amount)) return true   // 3. write only if it is still `seen`
    }
}

private fun teller(cas: Boolean) = thread {
    var seen = 0
    while (true) {
        while (round == seen) Thread.onSpinWait()         // wait for the next round
        seen = round
        if (seen < 0) return@thread
        if (cas) withdrawCas(80) else withdrawTwoCalls(80)
        done.incrementAndGet()
    }
}

fun main() {
    for (cas in listOf(false, true)) {
        round = 0
        val t1 = teller(cas)
        val t2 = teller(cas)
        var overdrawn = 0
        val rounds = 200_000
        for (r in 1..rounds) {
            balance.set(100)
            done.set(0)
            round = r                                     // the two threads withdraw now
            while (done.get() < 2) Thread.onSpinWait()
            if (balance.get() < 0) overdrawn++            // -60: the two withdrawals went through
        }
        round = -1
        t1.join()
        t2.join()
        println("%-28s rounds: %,d   rounds that ended at -60: %,d"
            .format(if (cas) "check in compareAndSet" else "get(), then addAndGet()", rounds, overdrawn))
    }
}

package workbench.concurrency.l08

import java.util.concurrent.atomic.AtomicLong

// Eight tellers each add 1,000,000 deposits of 1 cent to one balance, in three ways.
// While they work, main looks at their states each millisecond and counts the looks with a BLOCKED teller.
@Volatile private var plain = 0L                          // += on a volatile field: three steps
private var locked = 0L                                   // guarded by lock
private val lock = Any()
private val atomic = AtomicLong()                         // addAndGet: one step

fun main() {
    run("volatile long, +=", { plain += 1 }, { plain })
    run("synchronized", { synchronized(lock) { locked += 1 } }, { locked })
    run("AtomicLong", { atomic.addAndGet(1) }, { atomic.get() })
}

private fun run(how: String, deposit: () -> Unit, balance: () -> Long) {
    val tellers = List(8) { Thread { repeat(1_000_000) { deposit() } } }
    val t0 = System.nanoTime()
    tellers.forEach { it.start() }
    var looks = 0
    var looksWithBlocked = 0
    while (tellers.any { it.isAlive }) {
        looks++
        if (tellers.any { it.state == Thread.State.BLOCKED }) looksWithBlocked++
        Thread.sleep(1)
    }
    val ms = (System.nanoTime() - t0) / 1_000_000
    println("%-18s kept %,9d of 8,000,000 in %4d ms   looks with a BLOCKED teller: %d of %d"
        .format(how, balance(), ms, looksWithBlocked, looks))
}

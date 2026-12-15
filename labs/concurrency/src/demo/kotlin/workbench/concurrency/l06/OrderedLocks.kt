package workbench.concurrency.l06

import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// 200,000 opposite transfers with one global lock order. Try -Pargs=argument for the order of the arguments.
private class Acct(val id: Int, var balance: Long)

private val done = AtomicInteger()

fun main(args: Array<String>) {
    val ordered = args.firstOrNull() != "argument"
    val a = Acct(1, 1_000_000)
    val b = Acct(2, 1_000_000)
    val t0 = System.nanoTime()
    // daemon, so the JVM can exit after a deadlock
    val t1 = thread(name = "A-to-B", isDaemon = true) { repeat(100_000) { move(a, b, 1, ordered) } }
    val t2 = thread(name = "B-to-A", isDaemon = true) { repeat(100_000) { move(b, a, 1, ordered) } }
    t1.join(3_000)                           // wait 3 seconds at most
    t2.join(100)
    if (t1.isAlive || t2.isAlive) {
        println("stopped after %,d transfers: A-to-B is %s, B-to-A is %s".format(done.get(), t1.state, t2.state))
    } else {
        println("200,000 opposite transfers in %d ms, total still %,d"
            .format((System.nanoTime() - t0) / 1_000_000, a.balance + b.balance))
    }
}

private fun move(from: Acct, to: Acct, cents: Long, ordered: Boolean) {
    var first = from                         // the order of the arguments
    var second = to
    if (ordered && to.id < from.id) {
        first = to                           // lower id first, whatever the direction
        second = from
    }
    synchronized(first) {
        synchronized(second) {
            from.balance -= cents
            to.balance += cents
            done.incrementAndGet()
        }
    }
}

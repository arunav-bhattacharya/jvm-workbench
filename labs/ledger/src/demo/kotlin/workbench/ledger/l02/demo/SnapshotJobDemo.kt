package workbench.ledger.l02.demo

import java.util.concurrent.Executors
import java.util.concurrent.ThreadLocalRandom
import java.util.concurrent.TimeUnit
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.withLock

private class JobAccount(val id: Int) {
    val lock = ReentrantLock()
    var balance = 1_000L                                      // guarded by lock: 50,000 in total
}

private data class JobSnapshot(val balances: List<Long>, val total: Long, val version: Long)

private val jobAccounts = Array(50) { JobAccount(it) }
private var jobVersion = 0L                                   // guarded by: all account locks held
@Volatile private var latest: JobSnapshot? = null             // the newest published snapshot

/**
 * Four threads make 8,000,000 transfers between 50 accounts. One job takes a snapshot under all the
 * locks each 10 ms and publishes it in a volatile field, and the reader only reads that field.
 * Pass "each" to make the reader take its own snapshot for each read.
 */
fun main(args: Array<String>) {
    val each = args.firstOrNull() == "each"
    takeSnapshot()                                            // version 1: the opening balances
    val job = Executors.newSingleThreadScheduledExecutor(
        Thread.ofPlatform().name("ledger-snapshot").factory())   // its own thread, not a ledger pool thread
    if (!each) job.scheduleWithFixedDelay(::takeSnapshot, 10, 10, TimeUnit.MILLISECONDS)
    val writers = List(4) {
        Thread.ofPlatform().start {
            val rnd = ThreadLocalRandom.current()
            repeat(2_000_000) {
                val a = rnd.nextInt(50)
                var b = rnd.nextInt(49)
                if (b >= a) b++
                moveMoney(jobAccounts[a], jobAccounts[b], 1 + rnd.nextLong(500))
            }
        }
    }
    var reads = 0L
    var torn = 0L
    var wentBack = 0L
    var last = 0L
    val t0 = System.nanoTime()
    while (writers.any { it.isAlive }) {
        val s = if (each) takeSnapshot() else latest!!        // the page: its own snapshot, or the shared one
        reads++
        if (s.balances.sum() != 50_000L || s.total != 50_000L) torn++
        if (s.version < last) wentBack++
        last = s.version
    }
    val ms = (System.nanoTime() - t0) / 1_000_000             // the time that the 8,000,000 transfers took
    job.shutdownNow()
    println("%s: %,d versions, %,d reads, %,d torn, %,d with an older version than the read before"
        .format(if (each) "a snapshot for each read" else "one snapshot each 10 ms", latest!!.version, reads, torn, wentBack))
    println("8,000,000 transfers in %,d ms".format(ms))
}

// every lock, in id order: no transfer runs while we copy, so the copy is one instant
private fun takeSnapshot(): JobSnapshot {
    jobAccounts.forEach { it.lock.lock() }
    try {
        val copy = jobAccounts.map { it.balance }             // a new list that no other code holds
        val s = JobSnapshot(copy, copy.sum(), ++jobVersion)
        latest = s                                            // one volatile write publishes all of it
        return s
    } finally {
        jobAccounts.reversed().forEach { it.lock.unlock() }
    }
}

private fun moveMoney(from: JobAccount, to: JobAccount, cents: Long) {
    val first = if (from.id < to.id) from else to
    val second = if (first === from) to else from
    first.lock.withLock {
        second.lock.withLock {
            if (from.balance >= cents) { from.balance -= cents; to.balance += cents }
        }
    }
}

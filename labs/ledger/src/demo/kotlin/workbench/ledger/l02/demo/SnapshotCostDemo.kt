package workbench.ledger.l02.demo

import java.util.concurrent.locks.ReentrantLock

private class CostAccount(val id: String) {
    val lock = ReentrantLock()
    var balance = 1_000L
}

private data class CostSnapshot(val balances: Map<String, Long>, val total: Long)

/**
 * How long does one snapshot hold all the locks? No transfer runs in this demo: it measures the
 * locks and the copy only, for 50, 5,000 and 500,000 accounts.
 */
fun main() {
    val sizes = intArrayOf(50, 5_000, 500_000)
    val rounds = intArrayOf(200_000, 2_000, 20)
    for (k in sizes.indices) {
        val accounts = Array(sizes[k]) { CostAccount("acc-%06d".format(it)) }
        var total = 0L
        repeat(rounds[k]) { total += costSnapshot(accounts).total }   // a warm-up for the JIT compiler
        val t0 = System.nanoTime()
        repeat(rounds[k]) { total += costSnapshot(accounts).total }
        val micros = (System.nanoTime() - t0) / 1e3 / rounds[k]
        println("%,7d accounts: one snapshot holds the locks for %,.1f microseconds".format(sizes[k], micros))
        check(total == 2L * rounds[k] * sizes[k] * 1_000)
    }
}

private fun costSnapshot(accounts: Array<CostAccount>): CostSnapshot {
    accounts.forEach { it.lock.lock() }
    try {
        val copy = HashMap<String, Long>()
        var total = 0L
        for (a in accounts) {
            copy[a.id] = a.balance
            total += a.balance
        }
        return CostSnapshot(java.util.Map.copyOf(copy), total)
    } finally {
        for (i in accounts.indices.reversed()) accounts[i].lock.unlock()
    }
}

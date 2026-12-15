package workbench.jmm.l05

import kotlin.concurrent.thread

private class IssuerTable {
    @JvmField var rows = 0                       // plain fields, not final
    @JvmField var firstIssuer: String? = null
    init { rows = 3; firstIssuer = "Northwind Bank" }
}

private class PlainLazy {
    private var table: IssuerTable? = null       // broken: a plain field

    fun get(): IssuerTable {
        if (table == null) {                     // first check, no lock
            synchronized(this) {
                if (table == null) {             // second check, under the lock
                    table = IssuerTable()
                }
            }
        }
        return table!!                           // a plain read on the fast path
    }
}

private class VolatileLazy {
    @Volatile private var table: IssuerTable? = null   // correct: a volatile field

    fun get(): IssuerTable {
        table?.let { return it }                 // fast path: one volatile read
        synchronized(this) {
            table?.let { return it }
            val t = IssuerTable()
            table = t                            // a volatile write publishes the complete table
            return t
        }
    }
}

private const val TABLES = 1 shl 21              // 2,097,152 tables in each round
@Volatile private var go = -1                    // thread A writes it before each call, and thread B waits for it
@Volatile private var example: String? = null    // the first half-built table that a caller got

/**
 * Two threads ask a double-checked lazy for one card table at the same moment, 2,097,152 times in each round.
 * Counts the callers that got a table with a field that still had its default value.
 * One lazy keeps the table in a plain field, and the other keeps it in a volatile field.
 */
fun main() {
    for (round in 1..5) {
        val plain = Array(TABLES) { PlainLazy() }
        val safe = Array(TABLES) { VolatileLazy() }
        println("round %d: half-built tables  plain field: %,5d   volatile field: %d"
            .format(round, race { i -> plain[i].get() }, race { i -> safe[i].get() }))
    }
    println("each round: %,d tables, and two threads ask for each table at the same moment".format(TABLES))
    println("one half-built table: " + (example ?: "none in this launch"))
}

private fun race(get: (Int) -> IssuerTable): Int {
    val halfBuilt = IntArray(2)
    go = -1
    val b = thread(name = "caller-b") {
        var n = 0
        for (i in 0 until TABLES) {
            while (go < i) Thread.onSpinWait()   // wait until thread A starts on table i
            if (!complete(get(i))) n++
        }
        halfBuilt[1] = n
    }
    val a = thread(name = "caller-a") {
        var n = 0
        for (i in 0 until TABLES) {
            go = i                               // release thread B for table i
            if (!complete(get(i))) n++
        }
        halfBuilt[0] = n
    }
    a.join(); b.join()
    return halfBuilt[0] + halfBuilt[1]
}

private fun complete(t: IssuerTable): Boolean {
    val issuer = t.firstIssuer
    val rows = t.rows
    if (issuer != null && rows == 3) return true
    if (example == null) example = "rows=$rows firstIssuer=$issuer"
    return false
}

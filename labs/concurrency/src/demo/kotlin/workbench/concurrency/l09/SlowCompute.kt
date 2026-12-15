package workbench.concurrency.l09

import java.util.concurrent.ConcurrentHashMap
import kotlin.concurrent.thread

// One thread runs a compute() on account acct-1 that takes 120 ms. While it runs, four other threads
// use the map. Which of them wait?
private val balances = ConcurrentHashMap<String, Int>()
private val printLock = Any()

// The bin of a key in a table of 16 bins, with the formula of the JDK 25 source of ConcurrentHashMap.
private fun bin(key: String): Int {
    val h = key.hashCode()
    return (h xor (h ushr 16)) and 15
}

private fun timed(what: String, call: () -> Int?) = thread {
    val t0 = System.nanoTime()
    val result = call()
    val ms = (System.nanoTime() - t0) / 1_000_000
    synchronized(printLock) { println("%-36s returned %d after %3d ms".format(what, result, ms)) }
}

fun main() {
    val sameBin = generateSequence(3) { it + 1 }.map { "acct-$it" }.first { bin(it) == bin("acct-1") }
    for (k in listOf("acct-1", "acct-2", sameBin)) balances[k] = 500

    val slow = thread {
        balances.compute("acct-1") { _, v ->
            Thread.sleep(120)                                 // slow work in the function: the bin stays locked
            v!! + 20
        }
    }
    Thread.sleep(20)                                          // the compute is in its function now

    val others = listOf(
        timed("get(acct-1), a read") { balances["acct-1"] },
        timed("merge on acct-2, a different bin") { balances.merge("acct-2", 30, Int::plus) },
        timed("merge on $sameBin, the same bin") { balances.merge(sameBin, 30, Int::plus) },
        timed("merge on acct-1, the same key") { balances.merge("acct-1", 30, Int::plus) },
    )
    others.forEach { it.join() }
    slow.join()
    println("acct-1 at the end: ${balances["acct-1"]}")
}

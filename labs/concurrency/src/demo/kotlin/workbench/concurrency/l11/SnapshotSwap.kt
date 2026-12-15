package workbench.concurrency.l11

import java.util.concurrent.ConcurrentHashMap
import kotlin.concurrent.thread

// The price list of a shop. A refresher thread moves all four prices to one new version, again and again,
// while main reads all four prices for one second. A read that sees two versions saw half of a refresh.
private val ITEMS = listOf("bread", "milk", "eggs", "apples")

// 1. one shared map, changed in place (each put is thread-safe)
private val live = ConcurrentHashMap<String, Long>()
// 2. an immutable map in a volatile field, replaced in one write
@Volatile private var snapshot: Map<String, Long> = emptyMap()

@Volatile private var done = false
@Volatile private var published = 0L

private fun mixed(prices: Map<String, Long>): Boolean {
    val first = prices[ITEMS[0]]
    return ITEMS.any { prices[it] != first }
}

fun main() {
    val refresher = thread {
        var version = 1L
        while (!done) {
            for (p in ITEMS) live[p] = version                       // four puts: a reader can see a mix
            snapshot = java.util.Map.copyOf(ITEMS.associateWith { version })   // build the full map, then one write
            version++
        }
        published = version - 1
    }

    var mixedLive = 0L; var mixedSnapshot = 0L; var reads = 0L
    val end = System.nanoTime() + 1_000_000_000L
    while (System.nanoTime() < end) {
        reads++
        if (mixed(live)) mixedLive++
        if (mixed(snapshot)) mixedSnapshot++                         // one read of the field: one version
    }
    done = true
    refresher.join()
    println("reads of all four prices: %,d".format(reads))
    println("  one map, changed in place:      %,d reads saw two versions".format(mixedLive))
    println("  immutable map, one write:       %,d reads saw two versions".format(mixedSnapshot))
    println("new immutable maps in one second: %,d".format(published))
}

package workbench.executors.l08

import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executors
import java.util.stream.Collectors

private data class Sale(val waiter: String, val tipCents: Long)

private var sink = 0L                                  // uses each result, so the JIT compiler keeps the work

/** A call to the staff service: it waits 20 ms. */
private fun staffName(id: String): String {
    Thread.sleep(20)
    return "Name of $id"
}

private fun total(tips: Map<String, Long>): Long = tips.values.sum()

/** The tip report of the year: 400,000 sales of 40 waiters, and the name of each waiter from a slow service. */
fun main() {
    val sales: List<Sale> = (0 until 400_000).map { i -> Sale("waiter-${i % 40}", 100L + i % 900) }
    val expected = sales.sumOf { it.tipCents }
    println("400,000 sales of 40 waiters, the tips are %,d cents".format(expected))

    // 1. one HashMap, many threads
    for (round in 1..5) {
        val shared = HashMap<String, Long>()
        try {
            sales.parallelStream().forEach { s -> shared.merge(s.waiter, s.tipCents, Long::plus) }
            println("shared HashMap, round %d: %,d cents, %.1f%% of the tips".format(round, total(shared), 100.0 * total(shared) / expected))
        } catch (e: RuntimeException) {
            println("shared HashMap, round %d: threw %s".format(round, e.javaClass.simpleName))
        }
    }

    // 2. the stream builds the map
    val tipsByWaiter: Map<String, Long> = sales.parallelStream()
        .collect(Collectors.groupingBy({ s: Sale -> s.waiter }, Collectors.summingLong { s: Sale -> s.tipCents }))
    println("groupingBy:              %,d cents, %.1f%% of the tips".format(total(tipsByWaiter), 100.0 * total(tipsByWaiter) / expected))

    // 3. the 40 names: one call of 20 ms for each waiter
    val waiters = tipsByWaiter.keys.toList()
    var t = System.nanoTime()
    val inStream = waiters.parallelStream().collect(Collectors.toMap({ id: String -> id }, { id: String -> staffName(id) }))
    println("%d names in a parallel stream:    %,5d ms".format(inStream.size, (System.nanoTime() - t) / 1_000_000))
    Executors.newFixedThreadPool(40).use { io ->
        t = System.nanoTime()
        val calls = waiters.associateWith { id -> CompletableFuture.supplyAsync({ staffName(id) }, io) }
        val names = calls.mapValues { (_, name) -> name.join() }           // the thread of the report waits
        println("%d names on a pool of 40 threads: %,5d ms".format(names.size, (System.nanoTime() - t) / 1_000_000))
    }
    t = System.nanoTime()
    val inSequence = waiters.associateWith { id -> staffName(id) }
    println("%d names, one call after the other: %,3d ms".format(inSequence.size, (System.nanoTime() - t) / 1_000_000))

    // 4. is the parallel stream worth it for the totals? Three rounds; the last one counts
    var sequential = 0.0
    var parallel = 0.0
    repeat(3) {
        t = System.nanoTime()
        repeat(100) {
            sink += sales.stream().collect(Collectors.groupingBy({ s: Sale -> s.waiter }, Collectors.summingLong { s: Sale -> s.tipCents })).size
        }
        sequential = (System.nanoTime() - t) / 1e6 / 100
        t = System.nanoTime()
        repeat(100) {
            sink += sales.parallelStream().collect(Collectors.groupingBy({ s: Sale -> s.waiter }, Collectors.summingLong { s: Sale -> s.tipCents })).size
        }
        parallel = (System.nanoTime() - t) / 1e6 / 100
    }
    println("groupingBy, mean of 100 runs: sequential %.2f ms, parallel %.2f ms".format(sequential, parallel))
    if (sink == 42L) println(sink)
}

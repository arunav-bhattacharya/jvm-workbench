package workbench.functional.l05.demo

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory
import java.util.Locale

/** One batch in the log of the app. Three of five are golden. */
data class Batch(val grams: Int, val golden: Boolean)

private val batches = List(1_000_000) { i -> Batch(200 + i % 500, i % 5 < 3) }
private val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
private fun allocated() = threads.currentThreadAllocatedBytes

/** 100 runs so that the JIT compiler knows the code, and then 21 runs: the median time, and the bytes of one run. */
private fun measure(name: String, sum: () -> Long) {
    repeat(100) { sum() }
    val nanos = LongArray(21)
    val before = allocated()
    for (i in nanos.indices) { val start = System.nanoTime(); sum(); nanos[i] = System.nanoTime() - start }
    val bytes = (allocated() - before) / nanos.size
    nanos.sort()
    println("%-30s %6.2f ms  %,11d bytes  sum %,d".format(Locale.ROOT, name, nanos[10] / 1e6, bytes, sum()))
}

/** The grams of the golden batches, in four forms with the same result. No form can stop early. */
fun main() {
    measure("for loop") { var sum = 0L; for (b in batches) if (b.golden) sum += b.grams; sum }
    measure("sumOf") { batches.sumOf { if (it.golden) it.grams.toLong() else 0L } }
    measure("List: filter, map, sum") { batches.filter { it.golden }.map { it.grams.toLong() }.sum() }
    measure("Sequence: filter, map, sum") { batches.asSequence().filter { it.golden }.map { it.grams.toLong() }.sum() }

    // The same library classes now run with more lambdas, as in a large program.
    repeat(200) {
        batches.asSequence().filter { it.grams > 300 }.map { it.grams * 2L }.sum()
        batches.asSequence().filter { !it.golden }.map { it.grams + 1L }.sum()
        batches.asSequence().filter { it.grams < 250 }.map { it.grams - 1L }.sum()
    }
    measure("Sequence, after more lambdas") { batches.asSequence().filter { it.golden }.map { it.grams.toLong() }.sum() }
}

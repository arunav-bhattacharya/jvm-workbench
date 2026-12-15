package workbench.executors.l08

import java.util.Arrays
import java.util.LinkedList

private var sink = 0L                                  // uses each result, so the JIT compiler keeps the work

/** The mean time of one sum, in microseconds. */
private fun micros(numbers: LongArray, parallel: Boolean, runs: Int): Double {
    val t = System.nanoTime()
    repeat(runs) {
        val stream = Arrays.stream(numbers)
        sink += (if (parallel) stream.parallel() else stream).sum()
    }
    return (System.nanoTime() - t) / 1_000.0 / runs
}

/** The mean time of one sum over a list, in microseconds. */
private fun micros(numbers: List<Long>, parallel: Boolean, runs: Int): Double {
    val t = System.nanoTime()
    repeat(runs) {
        sink += (if (parallel) numbers.parallelStream() else numbers.stream()).mapToLong { it }.sum()
    }
    return (System.nanoTime() - t) / 1_000.0 / runs
}

/** The same 1,000,000 numbers in an ArrayList and in a LinkedList. */
private fun lists() {
    val array = ArrayList<Long>()
    for (i in 0L until 1_000_000L) array.add(i % 1_000)
    val linked = LinkedList(array)
    println("%12s  %14s  %14s".format("1,000,000 in", "sequential", "parallel"))
    for (list in listOf<List<Long>>(array, linked)) {
        micros(list, false, 30)                                    // two rounds with no measure: the JIT compiler works
        micros(list, true, 30)
        println("%12s  %,11.1f us  %,11.1f us".format(list.javaClass.simpleName, micros(list, false, 30), micros(list, true, 30)))
    }
}

/** The sum of n numbers with a sequential stream and with a parallel stream: the mean time of one run. Args: [list]. */
fun main(args: Array<String>) {
    if (args.firstOrNull() == "list") {
        lists()
        return
    }
    println("%12s  %14s  %14s".format("numbers", "sequential", "parallel"))
    for (n in intArrayOf(1_000, 100_000, 10_000_000)) {
        val numbers = LongArray(n) { i -> (i % 1_000).toLong() }
        val runs = maxOf(30, 30_000_000 / n)
        micros(numbers, false, runs)                               // two rounds with no measure: the JIT compiler works
        micros(numbers, true, runs)
        println("%,12d  %,11.1f us  %,11.1f us".format(n, micros(numbers, false, runs), micros(numbers, true, runs)))
    }
    if (sink == 42L) println(sink)
}

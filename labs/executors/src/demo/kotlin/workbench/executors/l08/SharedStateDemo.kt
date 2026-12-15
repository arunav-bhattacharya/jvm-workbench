package workbench.executors.l08

import java.util.Collections

/**
 * A parallel stream that writes to shared state, and the same job with a result that the stream builds.
 * Args: [loop] runs the shared ArrayList 300 times in one JVM.
 */
fun main(args: Array<String>) {
    val ids: List<Int> = (0 until 100_000).toList()
    if (args.firstOrNull() == "loop") {
        loop(ids)
        return
    }

    val shared = ArrayList<Int>()
    try {
        ids.parallelStream().forEach { id -> shared.add(id) }     // many threads, one ArrayList
        println("shared ArrayList:   %,d of %,d ids, in order: %b".format(shared.size, ids.size, shared == ids))
    } catch (e: ArrayIndexOutOfBoundsException) {
        println("shared ArrayList:   threw $e")
    }
    val locked = Collections.synchronizedList(ArrayList<Int>())
    ids.parallelStream().forEach { id -> locked.add(id) }         // one thread at a time, in the order of arrival
    println("synchronized list:  %,d of %,d ids, in order: %b".format(locked.size, ids.size, locked == ids))
    val ordered = ArrayList<Int>()
    ids.parallelStream().forEachOrdered { id -> ordered.add(id) } // one id at a time, in the order of the source
    println("forEachOrdered:     %,d of %,d ids, in order: %b".format(ordered.size, ids.size, ordered == ids))
    val collected = ids.parallelStream().map { it }.toList()      // the stream builds the list
    println("toList():           %,d of %,d ids, in order: %b".format(collected.size, ids.size, collected == ids))

    val total = LongArray(1)
    ids.parallelStream().forEach { id -> total[0] += id }         // read, add, write from many threads
    val sum = ids.parallelStream().mapToLong { it.toLong() }.sum()
    println("shared long[] sum:  %,d".format(total[0]))
    println("mapToLong().sum():  %,d".format(sum))
}

/** The shared ArrayList, 300 times: how frequently does it throw, and how frequently is it complete? */
private fun loop(ids: List<Int>) {
    var threw = 0
    var complete = 0
    var smallest = Int.MAX_VALUE
    repeat(300) {
        val shared = ArrayList<Int>()
        try {
            ids.parallelStream().forEach { id -> shared.add(id) }
            if (shared.size == ids.size) complete++
            smallest = minOf(smallest, shared.size)
        } catch (e: ArrayIndexOutOfBoundsException) {
            threw++
        }
    }
    println("300 rounds: %d threw ArrayIndexOutOfBoundsException, %d kept all %,d ids, the smallest list had %,d ids".format(
        threw, complete, ids.size, smallest))
}

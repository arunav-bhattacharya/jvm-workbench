package workbench.performance.l05

import com.sun.management.ThreadMXBean
import jdk.jfr.Recording
import java.lang.management.ManagementFactory

// Kotlin twin of EventCostDemo.java: one KStoreCallEvent around no work at all. First nobody records, then a recording is on.

private var filled = 0                                                // how often the fields were worked out

private fun record(doc: Int) {
    val event = KStoreCallEvent()
    event.begin()
    event.end()
    if (event.shouldCommit()) {
        event.shelf = "shelf-1"
        event.words = kCountWords("page $doc of the weekly report on rain")
        event.found = true
        event.commit()
        filled++
    }
}

private fun measure(name: String) {
    val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
    for (i in 0 until 200_000) record(i)                              // warm up
    val nanos = LongArray(11)
    filled = 0
    val before = threads.currentThreadAllocatedBytes
    for (round in nanos.indices) {
        val t0 = System.nanoTime()
        for (i in 0 until 100_000) record(i)
        nanos[round] = System.nanoTime() - t0
    }
    val bytes = threads.currentThreadAllocatedBytes - before
    nanos.sort()
    println("%-16s %7.1f ns   %5.0f bytes   fields filled %,d times of 1,100,000"
        .format(name, nanos[5] / 100_000.0, bytes / 1_100_000.0, filled))
}

fun main() {
    measure("nobody records")
    Recording().use {
        it.enable("workbench.StoreCall")
        it.start()
        measure("recording on")
    }
}

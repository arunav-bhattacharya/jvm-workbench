package workbench.memory.l05

import workbench.memory.Jvm
import workbench.memory.l04.serviceLoad
import kotlin.concurrent.thread

private const val THREADS = 8

/** A request thread waits in an allocation stall when the heap is full before ZGC has freed enough. */
private fun load() = List(THREADS) { thread { serviceLoad(2.0, 0.24 / THREADS) } }.forEach { it.join() }

/** Eight threads make garbage for two seconds under ZGC, with less and less heap. Counts the allocation stalls. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) return load()
    val stall = Regex("""Allocation Stall \(.*\) ([\d.]+)ms$""")
    for (heap in listOf("4g", "2g", "1g", "512m", "256m")) {
        val log = Jvm.lines(listOf("-XX:+UseZGC", "-Xmx$heap", "-Xlog:gc"), "workbench.memory.l05.HeadroomDemoKt", "load")
        val ms = log.mapNotNull { stall.find(it)?.groupValues?.get(1)?.toDouble() }
        println("-Xmx%-5s %4d collections, %5d stalls, the longest %6.1f ms".format(heap, log.count { "Collection (" in it }, ms.size, ms.maxOrNull() ?: 0.0))
    }
}

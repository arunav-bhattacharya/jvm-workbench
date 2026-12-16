package workbench.performance.l07

import java.lang.management.ManagementFactory

// Kotlin twin of LineCostDemo.java: the bytes of each suspect line of ktSlow alone.

private val counter = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean
private var sink = 0L                                                 // each result goes here, so C2 cannot drop the work

private inline fun bytesPerCall(ds: Array<KtDocument>, line: (KtDocument) -> Long): Double {
    var best = Double.MAX_VALUE
    repeat(10) {                                                      // the first rounds are the warm-up; keep the best one
        val before = counter.currentThreadAllocatedBytes
        for (i in 0 until 100_000) sink += line(ds[i and 4095])
        best = minOf(best, (counter.currentThreadAllocatedBytes - before) / 100_000.0)
    }
    return best
}

fun main() {
    val ds = ktDocuments(4_096)
    println("compile the pattern  %6.0f bytes".format(bytesPerCall(ds) { if (Regex("^[a-z]{2}$").matches(it.language)) 1L else 0L }))
    println("split the text       %6.0f bytes".format(bytesPerCall(ds) { it.text.split(' ').size.toLong() }))
    println("format the log line  %6.0f bytes".format(bytesPerCall(ds) {
        "document %s language=%s words=%d seconds=%d".format(it.id, it.language, 12L, 4L).length.toLong()
    }))
    println("the full step        %6.0f bytes".format(bytesPerCall(ds) { ktSlow(it) }))
}

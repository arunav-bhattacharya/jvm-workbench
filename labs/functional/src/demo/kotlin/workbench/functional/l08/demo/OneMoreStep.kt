package workbench.functional.l08.demo

import com.sun.management.ThreadMXBean
import kotlinx.collections.immutable.PersistentList
import kotlinx.collections.immutable.toPersistentList
import java.lang.management.ManagementFactory
import java.util.Locale

private val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
var kept: Any? = null   // keeps each result, so the JIT cannot remove the work

/** The mean of the bytes that this thread makes for one call. */
fun bytesOf(block: () -> Any): Long {
    repeat(2_000) { kept = block() }
    val before = threads.currentThreadAllocatedBytes
    repeat(1_000) { kept = block() }
    return (threads.currentThreadAllocatedBytes - before) / 1_000
}

fun main() {
    for (size in listOf(10, 1_000, 100_000)) {
        val steps: List<String> = List(size) { "step $it" }
        val edition: PersistentList<String> = steps.toPersistentList()
        println("%,7d steps: copy %,8d bytes, adding %,6d bytes".format(Locale.ROOT,
            size, bytesOf { steps + "bake" }, bytesOf { edition.adding("bake") }))
    }
}

package workbench.memory.l02

import com.sun.management.ThreadMXBean
import workbench.memory.Jvm
import java.lang.management.ManagementFactory

@JvmInline
value class FileSize(val bytes: Long) {
    operator fun plus(other: FileSize) = FileSize(bytes + other.bytes)
}

fun total(sizes: LongArray): FileSize {
    var total = FileSize(0)
    for (s in sizes) total += FileSize(s)
    return total
}

/** Adds 10,000 file sizes with a type of their own. -Xint: the interpreter only, so no compiler removes an object. */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        Jvm.run(listOf("-Xint"), "workbench.memory.l02.FileSizeDemoKt", "measure")
        return
    }
    val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
    val sizes = LongArray(10_000) { 1_000L + it }
    total(longArrayOf(1, 2))                                       // load the classes first
    val before = threads.currentThreadAllocatedBytes
    val sum = total(sizes)
    val bytes = threads.currentThreadAllocatedBytes - before
    println("value class: total %,d, allocated %,d bytes".format(sum.bytes, bytes))
}

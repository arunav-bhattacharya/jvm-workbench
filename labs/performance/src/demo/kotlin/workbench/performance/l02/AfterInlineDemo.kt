package workbench.performance.l02

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

// Kotlin twin of AfterInlineDemo.java: it counts the bytes that one call puts on the heap. range() makes a small object,
// and spread() needs only two numbers of it. The second JVM may not copy range() into spread().

data class Range(val low: Long, val high: Long)                      // the reading time in seconds, slow and quick reader

fun range(words: Long) = Range(words * 60 / 300, words * 60 / 200)

fun spread(words: Long): Long {
    val r = range(words)
    return r.high - r.low
}

private fun count(name: String) {
    val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
    var sum = 0L
    for (i in 0L until 200_000L) sum += spread(i)                    // warm up: C2 compiles spread()
    val before = threads.currentThreadAllocatedBytes
    for (i in 0L until 1_000_000L) sum += spread(i)
    val bytes = threads.currentThreadAllocatedBytes - before
    println("%-24s %5.1f bytes a call   (sum %d)".format(name, bytes / 1_000_000.0, sum))
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return count("range() not inlined")
    count("range() inlined")
    val java = ProcessHandle.current().info().command().orElse("java")
    ProcessBuilder(java, "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*AfterInline*::range",
        "-cp", System.getProperty("java.class.path"), "workbench.performance.l02.AfterInlineDemoKt", "child").inheritIO().start().waitFor()
}

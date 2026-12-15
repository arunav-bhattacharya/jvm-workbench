package workbench.memory.l06

import workbench.memory.Jvm
import workbench.memory.l04.serviceLoad

private val TIME = Regex(""" ([\d.]+)ms$""")
private val PAUSE = Regex("""GC\(\d+\) Pause .* ([\d.]+)ms$""")

private fun sum(name: String, pattern: Regex, log: List<String>) {
    val ms = log.mapNotNull { pattern.find(it)?.groupValues?.get(1)?.toDouble() }
    println("%-26s %3d lines, %7.1f ms".format(name, ms.size, ms.sum()))
}

/** One second of service load with -Xlog:gc. Prints the first line, one G1 cycle, and two sums of the times. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        serviceLoad(1.0, 0.45)
        return
    }
    val log = Jvm.lines(listOf("-XX:+UseG1GC", "-Xmx256m", "-Xlog:gc"), "workbench.memory.l06.GcLineDemoKt", "load")
    log.filter { "GC(0)" in it }.forEach(::println)
    println()
    val mark = log.indexOfFirst { "Concurrent Mark Cycle" in it }.coerceAtLeast(0)    // one full cycle: around the first concurrent mark
    val start = log.take(mark).indexOfLast { "(Concurrent Start)" in it }.coerceAtLeast(0)
    val size = log.drop(mark).indexOfFirst { "(Mixed)" in it }
    log.subList(start, mark + size + 1).forEach { println(it.substring(it.indexOf("GC("))) }
    println()
    sum("each line with ms:", TIME, log)
    sum("only lines with Pause:", PAUSE, log)
}

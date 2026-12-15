package workbench.memory.l04

import workbench.memory.Jvm

// "GC(12) Pause Young (Mixed) (G1 Evacuation Pause) ..." -> "Pause Young (Mixed)"
private val KIND = Regex("""GC\(\d+\) ((?:Pause \w+(?: \((?:Normal|Concurrent Start|Prepare Mixed|Mixed)\))?)|Concurrent \w+ Cycle)""")

/** Runs the load in a child JVM. [cacheShare] is the part of the heap that the cache may use. */
private fun child(cacheShare: String, vararg flags: String): List<String> =
    Jvm.lines(listOf("-XX:+UseG1GC", "-Xlog:gc") + flags, "workbench.memory.l04.G1CycleDemoKt", "load", cacheShare)

private fun room(cacheShare: String, vararg flags: String) {
    val log = child(cacheShare, *flags)
    println("%-34s %3d pauses with an evacuation failure, %d full GCs".format(
        flags.joinToString(" "), log.count { "(Evacuation Failure" in it }, log.count { "Pause Full" in it }))
}

/**
 * Runs the service load for 3 seconds in a child JVM with a tight 256 MB G1 heap, then counts each
 * kind of GC event and prints the first line of each kind. The argument `log` prints the first 80 lines of the log,
 * and `room` compares four settings with a cache of the same size.
 */
fun main(args: Array<String>) {
    val mode = args.firstOrNull()
    if (mode == "load") {
        serviceLoad(3.0, args[1].toDouble())
        return
    }
    if (mode == "room") {
        room("0.60", "-Xmx256m")                                   // the cache may use 154 MB in each of the four cases
        room("0.60", "-Xmx256m", "-XX:MaxGCPauseMillis=20")
        room("0.30", "-Xmx512m")
        room("0.15", "-Xmx1g")
        return
    }
    val log = child("0.60", "-Xmx256m")
    if (mode == "log") {
        log.take(80).forEach(::println)
        return
    }
    val events = log.mapNotNull { line ->
        val kind = KIND.find(line)?.groupValues?.get(1)
        if (kind == null || line.endsWith("Cycle")) null else kind to line   // skip the "cycle started" half
    }
    events.groupingBy { it.first }.eachCount().toSortedMap().forEach { (kind, n) -> println("%4d x %s".format(n, kind)) }
    println("${events.count { "(Evacuation Failure" in it.second }} pauses had an evacuation failure")   // JDK 25 adds a reason after a colon
    println()
    events.distinctBy { it.first }.forEach { println(it.second) }                    // in the order they first happened
}

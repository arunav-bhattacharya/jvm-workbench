package workbench.memory.l05

import workbench.memory.Jvm

private const val UPLOADS = 5_000_000
private const val USERS = 500
private val EPSILON = listOf("-XX:+UnlockExperimentalVMOptions", "-XX:+UseEpsilonGC")

private fun boxedTotals(uploads: Int): Long {
    val totals = HashMap<Int, Long>()
    for (i in 0 until uploads) totals.merge(i % USERS, 1_000L + i % 9_000) { a, b -> a + b }       // each sum is a new Long
    return totals.values.sum()
}

private fun primitiveTotals(uploads: Int): Long {
    val totals = LongArray(USERS)
    for (i in 0 until uploads) totals[i % USERS] += 1_000L + i % 9_000                             // no new object
    return totals.sum()
}

/** Runs one version in a child JVM, and returns the last line of its output. */
private fun run(gc: List<String>, heap: String, version: String, uploads: Int): String {
    val out = Jvm.lines(gc + listOf("-Xmx$heap", "-Xlog:gc"), "workbench.memory.l05.EpsilonDemoKt", version, "$uploads")
    val end = out.firstOrNull { it.startsWith("finished") || it.startsWith("Terminating") } ?: "?"
    return if (heap == "1g") end + ", " + out.last().replace(Regex(""".* (\d+[KM]) \(.*used"""), "$1 used") else end
}

/**
 * Epsilon never frees anything, so a heap of 64 MB is an allocation budget. Two versions of the upload
 * report (the bytes of each user) run against that budget. Each case is a child JVM.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        val uploads = args[1].toInt()
        println("finished, total " + if (args[0] == "boxed") boxedTotals(uploads) else primitiveTotals(uploads))
        return
    }
    println("Epsilon, 64 MB, primitive: " + run(EPSILON, "64m", "primitive", UPLOADS))
    println("Epsilon, 64 MB, boxed:     " + run(EPSILON, "64m", "boxed", UPLOADS))
    println("G1,      64 MB, boxed:     " + run(listOf("-XX:+UseG1GC"), "64m", "boxed", UPLOADS))
    println()
    println("Epsilon, 1 GB, primitive, 5,000,000 uploads: " + run(EPSILON, "1g", "primitive", UPLOADS))
    for (uploads in listOf(1_000_000, 2_000_000, UPLOADS)) {
        println("Epsilon, 1 GB, boxed, %,d uploads:     %s".format(uploads, run(EPSILON, "1g", "boxed", uploads)))
    }
}

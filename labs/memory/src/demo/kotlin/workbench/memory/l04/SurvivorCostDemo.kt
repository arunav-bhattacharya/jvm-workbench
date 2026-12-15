package workbench.memory.l04

import workbench.memory.Jvm

@Volatile private var keep: Any? = null

/** Keeps [liveMb] of small arrays, and makes garbage until eden is full. */
private fun fillEden(liveMb: Int) {
    val live = Array(liveMb * 1_000) { ByteArray(1_024) }          // 1,000 arrays of about 1 KB in each MB
    repeat(1_000_000) { keep = ByteArray(1_024) }                  // about 1 GB of garbage
    keep = live
}

/** Young collections with the same full eden, and with more and more survivors. Each case is a child JVM. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        fillEden(args[0].toInt())
        return
    }
    // eden is 500 MB or more in each case: -Xmn600m sets the size of the young generation
    val flags = listOf("-XX:+UseG1GC", "-Xms3g", "-Xmx3g", "-Xmn600m", "-Xlog:gc")
    for (liveMb in listOf(0, 5, 50, 100, 200)) {
        val lines = List(5) {
            Jvm.lines(flags, "workbench.memory.l04.SurvivorCostDemoKt", "$liveMb").first { "GC(0) Pause Young" in it }.split(" ")
        }                                                          // the last two words: 601M->1M(3072M) 3.084ms
        val ms = lines.map { it.last().removeSuffix("ms").toDouble() }.sorted()
        println("%3d MB kept: %-18s pause %5.1f ms (the middle one of 5 runs)".format(liveMb, lines[0][lines[0].size - 2], ms[2]))
    }
}

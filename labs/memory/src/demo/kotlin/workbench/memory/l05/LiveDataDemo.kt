package workbench.memory.l05

import workbench.memory.Jvm

@Volatile private var liveSink: Any? = null

/** Keeps [liveMb] of arrays of 1 KB, and then makes 4 GB of garbage. */
private fun load(liveMb: Int) {
    val live = Array(liveMb * 1_000) { ByteArray(1_024) }
    repeat(4_000_000) { liveSink = ByteArray(1_024) }
    liveSink = live
}

/** The longest pause when 5 MB stay alive, and when 200 MB stay alive: G1 and ZGC. Each case is a child JVM. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) return load(args[0].toInt())
    val pause = Regex("""Pause .*?([\d.]+)ms$""")
    for (gc in listOf("-XX:+UseG1GC", "-XX:+UseZGC")) {
        for (liveMb in listOf(5, 50, 200)) {
            val log = Jvm.lines(listOf(gc, "-Xms3g", "-Xmx3g", "-Xlog:gc,gc+phases"), "workbench.memory.l05.LiveDataDemoKt", "$liveMb")
            val ms = log.mapNotNull { pause.find(it)?.groupValues?.get(1)?.toDouble() }
            println("%-14s %3d MB alive: %3d pauses, the longest %7.3f ms".format(gc, liveMb, ms.size, ms.maxOrNull() ?: 0.0))
        }
    }
}

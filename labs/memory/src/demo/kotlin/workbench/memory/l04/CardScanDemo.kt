package workbench.memory.l04

import workbench.memory.Jvm

private var old: Array<Any?> = emptyArray()
@Volatile private var garbage: Any? = null

private fun load(writes: Int) {
    old = arrayOfNulls(100_000_000)                                // larger than half a region, so it is old at once
    val step = if (writes == 0) 0 else old.size / writes
    for (i in 0 until writes) old[i * step] = ByteArray(16)        // a young object in an old array
    repeat(1_000_000) { garbage = ByteArray(1_024) }               // about 1 GB of garbage: eden becomes full
}

/**
 * An old array of 400 MB: 781,250 cards of 512 bytes. The program writes new objects into it, and G1 logs how many
 * cards the first young collection reads. Each case is a child JVM.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        load(args[0].toInt())
        return
    }
    val flags = listOf("-XX:+UseG1GC", "-Xms3g", "-Xmx3g", "-Xmn600m", "-Xlog:gc,gc+phases=trace")
    for (writes in listOf(0, 10, 10_000)) {
        val first = Jvm.lines(flags, "workbench.memory.l04.CardScanDemoKt", "$writes").filter { "GC(0)" in it }
        val cards = first.first { "Scanned Cards:" in it }.replace(Regex(".*Sum: (\\d+),.*"), "$1")
        val pause = first.first { "Pause Young" in it }.replace(Regex(".*\\) "), "")
        println("%,6d writes: %6s of 781,250 cards read, pause %s".format(writes, cards, pause))
    }
}

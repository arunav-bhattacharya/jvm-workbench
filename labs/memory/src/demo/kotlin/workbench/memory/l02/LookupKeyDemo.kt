package workbench.memory.l02

import com.sun.management.ThreadMXBean
import workbench.memory.Jvm
import java.lang.management.ManagementFactory

private data class ThumbKey(val name: String, val width: Int, val height: Int)

private val THREADS = ManagementFactory.getThreadMXBean() as ThreadMXBean
private val byText = HashMap<String, ByteArray>()
private val byKey = HashMap<ThumbKey, ByteArray>()
private val NAMES = Array(100) { "photo-$it.jpg" }

private fun findFormat(name: String, width: Int, height: Int): ByteArray? =
    byText["%s@%dx%d".format(name, width, height)]

private fun findConcat(name: String, width: Int, height: Int): ByteArray? =
    byText["$name@${width}x$height"]

private fun findRecord(name: String, width: Int, height: Int): ByteArray? =
    byKey[ThumbKey(name, width, height)]

private fun show(what: String, find: (Int) -> ByteArray?) {
    var first = 0L
    var last = 0L
    var found = 0
    for (round in 1..20) {
        val before = THREADS.currentThreadAllocatedBytes
        for (i in 0 until 10_000) if (find(i % 100) != null) found++
        last = THREADS.currentThreadAllocatedBytes - before
        if (round == 1) first = last
    }
    println("%-14s round 1: %4d bytes, round 20: %4d bytes for each lookup (%,d found)".format(what, first / 10_000, last / 10_000, found))
}

/**
 * Three keys for one cache: the bytes of 10,000 lookups, in the first round and in round 20.
 * With JVM flags as arguments, for example -Pargs=-XX:-DoEscapeAnalysis, it runs again in a child JVM.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        Jvm.run(args.toList(), "workbench.memory.l02.LookupKeyDemoKt")
        return
    }
    for (name in NAMES) {
        byText["$name@160x120"] = ByteArray(8)
        byKey[ThumbKey(name, 160, 120)] = ByteArray(8)
    }
    show("String.format") { findFormat(NAMES[it], 160, 120) }
    show("concatenation") { findConcat(NAMES[it], 160, 120) }
    show("data class key") { findRecord(NAMES[it], 160, 120) }
}

package workbench.memory.l05

import com.sun.management.ThreadMXBean
import workbench.memory.Jvm
import java.lang.management.ManagementFactory

/** The same class as in the lesson on object layout. Two of its six fields are references. */
private class SizedThumbnail {
    var cached = false
    var format: Byte = 0
    var width = 0
    var createdAtMillis = 0L
    var name: String? = null
    var pixels: ByteArray? = null
}

@Volatile private var sizeSink: Any? = null

private fun measure() {
    val thread = ManagementFactory.getThreadMXBean() as ThreadMXBean
    repeat(20_000) { sizeSink = SizedThumbnail() }                     // load the class first
    thread.currentThreadAllocatedBytes
    val before = thread.currentThreadAllocatedBytes
    repeat(10_000) { sizeSink = SizedThumbnail() }
    val bytes = thread.currentThreadAllocatedBytes - before
    println("10,000 thumbnails: %,d bytes, %d for each".format(bytes, bytes / 10_000))
}

/** The size of one Thumbnail with the 4-byte references of G1 and with the 8-byte references of ZGC. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) return measure()
    for (flags in listOf(listOf("-XX:+UseG1GC"), listOf("-XX:+UseShenandoahGC"), listOf("-XX:+UseZGC"),
            listOf("-XX:+UseZGC", "-XX:+UseCompactObjectHeaders"))) {
        println("%-46s %s".format(flags.joinToString(" "), Jvm.lines(flags, "workbench.memory.l05.ReferenceSizeDemoKt", "measure").last()))
    }
}

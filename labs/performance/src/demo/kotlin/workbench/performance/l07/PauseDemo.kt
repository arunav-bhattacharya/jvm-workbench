package workbench.performance.l07

import jdk.jfr.Recording
import jdk.jfr.consumer.RecordingFile
import java.nio.file.Files
import java.time.Instant
import kotlin.concurrent.thread

// Kotlin twin of PauseDemo.java: do the slow calls wait for the garbage collector? Four threads run ktSlow for
// 3 seconds in a JVM with 256 MB. The demo compares each call over 0.5 ms with the GC pauses of JFR.

private class Span(val start: Instant, val end: Instant) {
    fun meets(other: Span) = start < other.end && other.start < end
}

private fun child() {
    val ds = ktDocuments(4_096)
    val slow = List(4) { ArrayList<Span>() }
    val calls = LongArray(4)
    val file = Files.createTempFile("pauses", ".jfr")
    Recording().use { recording ->
        recording.enable("jdk.GCPhasePause").withoutThreshold()
        recording.start()
        val end = System.nanoTime() + 3_000_000_000L
        (0 until 4).map { id ->
            thread {
                var sum = 0L
                var n = 0L
                var i = id
                while (System.nanoTime() < end) {
                    val t0 = System.nanoTime()
                    sum += ktSlow(ds[i++ and 4095])
                    val nanos = System.nanoTime() - t0
                    if (nanos > 500_000) {                            // rare, so this adds almost no garbage
                        val now = Instant.now()
                        slow[id] += Span(now.minusNanos(nanos), now)
                    }
                    n++
                }
                calls[id] = n
                if (sum == 42L) println()
            }
        }.forEach { it.join() }
        recording.dump(file)
    }
    val pauses = RecordingFile.readAllEvents(file).map { Span(it.startTime, it.endTime) }
    Files.delete(file)
    val all = slow.flatten()
    println("%,d calls, %d GC pauses".format(calls.sum(), pauses.size))
    println("calls over 0.5 ms: %d, and %d of them met a GC pause".format(all.size, all.count { call -> pauses.any(call::meets) }))
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return child()
    val java = ProcessHandle.current().info().command().orElse("java")
    ProcessBuilder(java, "-Xmx256m", "-Xlog:jfr+startup=off", "-cp", System.getProperty("java.class.path"),
        "workbench.performance.l07.PauseDemoKt", "child").inheritIO().start().waitFor()
}

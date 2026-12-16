package workbench.performance.l05

import jdk.jfr.consumer.RecordedEvent
import jdk.jfr.consumer.RecordingFile
import java.nio.file.Files
import java.nio.file.Path
import java.time.Duration
import java.time.Instant

// Kotlin twin of OneClockDemo.java: the longest wait for the archive lock in the recording of JfrDemoKt, and all that happened
// at the same time in the thread that waited and in the thread that had the lock. The start of the wait is 0 ms.

private val names = setOf("workbench.StoreCall", "jdk.JavaMonitorEnter", "jdk.ThreadSleep", "jdk.GarbageCollection")

private val RecordedEvent.kind: String get() = eventType.name
private val RecordedEvent.who: String
    get() = (if (hasField("eventThread")) getThread("eventThread") else null)?.javaName ?: "JVM"

private fun millis(from: Instant, to: Instant) = Duration.between(from, to).toNanos() / 1e6

fun main(args: Array<String>) {
    val file = Path.of(args.firstOrNull() ?: "build/perf05-kt.jfr")
    if (!Files.exists(file)) return println("run JfrDemoKt first: it writes $file")
    val events = RecordingFile.readAllEvents(file).filter { it.kind in names }

    val wait = events.filter { it.kind == "jdk.JavaMonitorEnter" && it.who.startsWith("report-") }.maxBy { it.duration }
    val owner = wait.getThread("previousOwner").javaName
    println("%s waited %.1f ms, and %s had the lock before it".format(wait.who, millis(wait.startTime, wait.endTime), owner))

    println("%8s %8s  %-9s %s".format("from ms", "to ms", "thread", "event"))
    events.filter { it.endTime > wait.startTime && it.startTime < wait.endTime }
        .filter { it.who in setOf(wait.who, owner, "JVM") || it.kind == "jdk.GarbageCollection" }
        .sortedBy { it.startTime }
        .forEach {
            println("%8.1f %8.1f  %-9s %s".format(millis(wait.startTime, it.startTime), millis(wait.startTime, it.endTime), it.who, it.kind))
        }
}

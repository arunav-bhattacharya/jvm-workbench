package workbench.performance.l06

import jdk.jfr.Recording
import jdk.jfr.consumer.RecordingFile
import java.nio.file.Files
import java.time.Duration
import kotlin.concurrent.thread

// Kotlin twin of BiasDemo.java: two profilers look at the same threads at the same time. Both find the split of Kotlin.
// stackTrace sees a thread only where it can stop. JFR notes the place where the thread was.

private const val SPLIT = "kotlin.text.StringsKt__StringsKt.split\$StringsKt__StringsKt"

private fun print(name: String, stacks: List<List<String>>) {
    val tops = stacks.filter { SPLIT in it }.map { it.first() }       // each list has the top first
    println("$name, ${tops.size} samples in split:")
    tops.groupingBy { it }.eachCount().entries.sortedByDescending { it.value }.take(3)
        .forEach { println("  %5.1f%%  %s".format(100.0 * it.value / tops.size, it.key)) }
}

fun main() {
    val byHand = mutableListOf<List<String>>()
    val file = Files.createTempFile("bias", ".jfr")
    Recording().use { recording ->
        recording.enable("jdk.ExecutionSample").withPeriod(Duration.ofMillis(10))
        recording.start()
        val work = thread { kHammer(4, System.nanoTime() + 5_000_000_000L) }
        while (work.isAlive) {
            Thread.sleep(10)
            for (t in Thread.getAllStackTraces().keys.filter { it.name.startsWith("report-") })
                byHand += t.stackTrace.map { "${it.className}.${it.methodName}" }
        }
        recording.dump(file)
    }
    val byJfr = RecordingFile.readAllEvents(file).filter { it.eventType.name == "jdk.ExecutionSample" }
        .map { e -> e.stackTrace.frames.map { "${it.method.type.name}.${it.method.name}" } }
    Files.delete(file)
    print("stackTrace", byHand)
    print("JFR", byJfr)
}

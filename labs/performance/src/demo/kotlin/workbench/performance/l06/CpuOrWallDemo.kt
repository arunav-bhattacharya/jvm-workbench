package workbench.performance.l06

import jdk.jfr.Recording
import jdk.jfr.consumer.RecordingFile
import java.nio.file.Files
import java.time.Duration
import kotlin.concurrent.thread

// Kotlin twin of CpuOrWallDemo.java: one thread asks the document store, which sleeps for 8 ms, and then works on the answer.
// A CPU profile and a wall profile of the same 4 seconds say different things about it.

private fun askStore() = Thread.sleep(8)

private fun work(ds: Array<KDocument>, i: Int): Long {
    var sum = 0L
    for (k in 0 until 1_000) sum += kReadingSeconds(ds[(i + k) and 4095])
    return sum
}

private fun reports(until: Long) {
    val ds = kDocuments(4_096)
    var sum = 0L
    var i = 0
    while (System.nanoTime() < until) { askStore(); sum += work(ds, i++) }
    if (sum == 42L) println()
}

// the first function of ours, from the top
private fun stepOf(methods: List<String>) = methods.firstOrNull { it == "askStore" || it == "work" } ?: "other"

private fun print(name: String, steps: List<String>) {
    val shares = steps.groupingBy { it }.eachCount().toSortedMap().map { (s, n) -> "  $s ${Math.round(100.0 * n / steps.size)}%" }
    println("%-5s%s   (%d samples)".format(name, shares.joinToString(""), steps.size))
}

fun main() {
    val wall = mutableListOf<String>()
    val file = Files.createTempFile("wall", ".jfr")
    Recording().use { recording ->
        recording.enable("jdk.ExecutionSample").withPeriod(Duration.ofMillis(10))        // only threads that run
        recording.start()
        val reports = thread(name = "reports") { reports(System.nanoTime() + 4_000_000_000L) }
        while (reports.isAlive) {
            Thread.sleep(10)
            val stack = reports.stackTrace                                               // in each state: running, asleep, waiting
            if (stack.isNotEmpty()) wall += stepOf(stack.map { it.methodName })
        }
        recording.dump(file)
    }
    val cpu = RecordingFile.readAllEvents(file)
        .filter { it.eventType.name == "jdk.ExecutionSample" && it.getThread("sampledThread").javaName == "reports" }
        .map { e -> stepOf(e.stackTrace.frames.map { it.method.name }) }
    Files.delete(file)
    print("cpu", cpu)
    print("wall", wall)
}

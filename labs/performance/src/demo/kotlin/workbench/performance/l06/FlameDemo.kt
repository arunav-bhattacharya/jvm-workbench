package workbench.performance.l06

import jdk.jfr.Recording
import jdk.jfr.consumer.RecordedEvent
import jdk.jfr.consumer.RecordingFile
import java.nio.file.Files
import java.nio.file.Path
import java.time.Duration

// Kotlin twin of FlameDemo.java: it runs kReadingSeconds for 5 seconds with JFR, and draws a flame graph of the samples.
// cpu (the default): a sample is a moment when a thread ran. alloc: a sample is memory for new objects, in bytes.

private class Box(val name: String) {
    var total = 0L                                                    // the width: samples here and in all boxes above
    val above = sortedMapOf<String, Box>()                            // sorted by name, and not by time
}

/** Adds one stack: each box on the way from the root to the top gets the weight of the sample. */
private fun add(root: Box, stack: List<String>, weight: Long) {
    var box = root
    box.total += weight
    for (frame in stack) {
        box = box.above.getOrPut(frame) { Box(frame) }
        box.total += weight
    }
}

private fun stackOf(e: RecordedEvent): List<String> =                 // JFR has the top first, we want the root first
    e.stackTrace.frames.reversed().map { "${it.method.type.name}.${it.method.name}" }

private fun draw(box: Box, start: Double, width: Double, level: Int, html: StringBuilder) {
    if (width < 0.15) return                                          // too small to see
    val label = box.name.replace(Regex("^(?:[a-z0-9_]+\\.)+"), "").replace("<", "&lt;")
    val hue = 20 + Math.abs(box.name.hashCode() % 35)
    html.append("<div title=\"${box.name.replace("<", "&lt;")}  ${box.total}\" style=\"left:$start%;width:$width%;")
        .append("bottom:${level * 21}px;background:hsl($hue 80% 72%)\">$label</div>\n")
    var left = start
    for (b in box.above.values) {
        val w = width * b.total / box.total
        draw(b, left, w, level + 1, html)
        left += w
    }
}

private fun find(box: Box, end: String): Box? =
    if (box.name.endsWith(end)) box else box.above.values.firstNotNullOfOrNull { find(it, end) }

fun main(args: Array<String>) {
    val alloc = args.firstOrNull() == "alloc"
    val event = if (alloc) "jdk.ObjectAllocationSample" else "jdk.ExecutionSample"
    val jfr = Files.createTempFile("flame", ".jfr")
    Recording().use { recording ->
        if (alloc) recording.enable(event).with("throttle", "1000/s") else recording.enable(event).withPeriod(Duration.ofMillis(10))
        recording.start()
        kHammer(4, System.nanoTime() + 5_000_000_000L)
        recording.dump(jfr)
    }
    val root = Box("all")
    val collapsed = sortedMapOf<String, Long>()
    var samples = 0
    for (e in RecordingFile.readAllEvents(jfr)) {
        if (e.eventType.name != event || e.stackTrace == null) continue
        val thread = (if (alloc) e.thread else e.getThread("sampledThread")).javaName ?: continue
        if (!thread.startsWith("report-")) continue
        val weight = if (alloc) e.getLong("weight") else 1L
        val stack = if (alloc) stackOf(e) + e.getClass("objectClass").name else stackOf(e)   // the class of the object is the top box
        add(root, stack, weight)
        collapsed.merge(stack.joinToString(";"), weight, Long::plus)
        samples++
    }
    Files.delete(jfr)

    println("%,d samples. The boxes on top of kReadingSeconds:".format(samples))
    val step = find(root, ".kReadingSeconds")!!
    for (b in step.above.values) if (100.0 * b.total / root.total >= 1) println("  %5.1f%%  %s".format(100.0 * b.total / root.total, b.name))
    println("  %5.1f%%  kReadingSeconds itself".format(100.0 * (step.total - step.above.values.sumOf { it.total }) / root.total))

    val name = if (alloc) "flame-alloc-kt" else "flame-cpu-kt"
    val text = Path.of("build", "$name.collapsed").toAbsolutePath()
    val page = Path.of("build", "$name.html").toAbsolutePath()
    Files.write(text, collapsed.map { (stack, n) -> "$stack $n" })
    val html = StringBuilder("<!doctype html><meta charset=utf-8><title>$name</title><style>body{margin:0;height:900px;position:relative;")
        .append("font:12px sans-serif}div{position:absolute;box-sizing:border-box;height:20px;overflow:hidden;white-space:nowrap;border:1px solid #fff;padding:2px 3px}</style>\n")
    draw(root, 0.0, 100.0, 0, html)
    Files.writeString(page, html)
    println("stacks as text:  $text")
    println("the flame graph: $page")
}

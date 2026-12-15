package workbench.memory.l01

import workbench.memory.Jvm
import java.lang.management.ManagementFactory
import java.nio.ByteBuffer
import java.util.concurrent.CountDownLatch
import javax.management.ObjectName
import kotlin.concurrent.thread

private const val MB = 1024 * 1024
private val AREA = Regex("""^-?\s*(Total|[A-Z][\w ]+?):? \(?reserved=\d+KB, committed=(\d+)KB""")

/**
 * Starts a child JVM with -Xmx256m that holds 100 MB of arrays, 50 more threads and a 64 MB direct buffer.
 * Then it prints the JVM's own account of its memory (Native Memory Tracking, NMT).
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        Jvm.run(listOf("-Xmx256m", "-XX:+UseG1GC", "-XX:NativeMemoryTracking=summary"), "workbench.memory.l01.ProcessMemoryDemoKt", "child")
        return
    }
    val arrays = List(200) { ByteArray(MB / 2) }                     // 100 MB on the heap
    val direct = ByteBuffer.allocateDirect(64 * MB)                  // 64 MB outside the heap
    val never = CountDownLatch(1)
    repeat(50) { thread(isDaemon = true) { never.await() } }

    val report = ManagementFactory.getPlatformMBeanServer().invoke(
        ObjectName("com.sun.management:type=DiagnosticCommand"), "vmNativeMemory",
        arrayOf<Any>(arrayOf("summary")), arrayOf(Array<String>::class.java.name)) as String
    for (line in report.lines()) {
        val (area, committed) = AREA.find(line)?.destructured ?: continue
        if (committed.toLong() >= 1024) {                            // leave out the areas under 1 MB
            println("%-20s committed %6.1f MB".format(area, committed.toLong() / 1024.0))
        }
    }
    println("arrays ${arrays.size}, buffer ${direct.capacity() / MB} MB, live threads ${ManagementFactory.getThreadMXBean().threadCount}")
}

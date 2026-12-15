package workbench.memory.l07

import workbench.memory.Jvm
import java.lang.management.ManagementFactory
import java.nio.ByteBuffer
import java.util.concurrent.CountDownLatch
import javax.management.ObjectName
import kotlin.concurrent.thread

private val ROW = Regex("""^-?\s*(Total|[A-Z][\w ]+?):? \(?reserved=(\d+)MB(?: ([+-]\d+)MB)?, committed=(\d+)MB(?: ([+-]\d+)MB)?""")

// the same as: jcmd <pid> VM.native_memory <options>
private fun nativeMemory(vararg options: String): String = ManagementFactory.getPlatformMBeanServer().invoke(
    ObjectName("com.sun.management:type=DiagnosticCommand"), "vmNativeMemory",
    arrayOf<Any>(options), arrayOf(Array<String>::class.java.name)) as String

/**
 * Native Memory Tracking in a child JVM: the summary at the start, and then what changed after a direct buffer of 64 MB
 * and 100 more threads. Then a direct buffer that is larger than -XX:MaxDirectMemorySize.
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        Jvm.run(listOf("-Xmx256m", "-XX:NativeMemoryTracking=summary"), "workbench.memory.l07.NmtDemoKt", "track")
        Jvm.run(listOf("-Xmx256m", "-XX:MaxDirectMemorySize=32m"), "workbench.memory.l07.NmtDemoKt", "limit")
        return
    }
    if (args[0] == "limit") {
        try {
            ByteBuffer.allocateDirect(64 * 1024 * 1024)
        } catch (e: OutOfMemoryError) {
            println("with -XX:MaxDirectMemorySize=32m: $e")
        }
        return
    }
    println("at the start, committed:")
    nativeMemory("summary", "scale=MB").lines().mapNotNull { ROW.find(it)?.groupValues }.filter { it[4] != "0" }
        .forEach { println("  %-20s %5s MB".format(it[1], it[4])) }
    nativeMemory("baseline")

    val direct = ByteBuffer.allocateDirect(64 * 1024 * 1024)                 // network code often keeps its data in these
    val never = CountDownLatch(1)
    repeat(100) { thread(isDaemon = true) { try { never.await() } catch (e: InterruptedException) { } } }
    println("what changed after a direct buffer of ${direct.capacity() / 1024 / 1024} MB and 100 threads:")
    nativeMemory("summary.diff", "scale=MB").lines().mapNotNull { ROW.find(it)?.groupValues }.filter { it[3] != "" || it[5] != "" }
        .forEach { println("  %-20s committed %4s MB, reserved %5s MB".format(it[1], it[5].ifEmpty { "0" }, it[3].ifEmpty { "0" })) }
}

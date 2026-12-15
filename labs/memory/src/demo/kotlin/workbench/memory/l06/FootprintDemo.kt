package workbench.memory.l06

import workbench.memory.Jvm
import java.lang.management.ManagementFactory
import java.nio.ByteBuffer
import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

private const val MB = 1024 * 1024

/** The resident memory of a process in MB: the pages that are in RAM now. Works on macOS and on Linux. */
internal fun residentMb(pid: Long): Long {
    val ps = ProcessBuilder("ps", "-o", "rss=", "-p", "$pid").start()
    val kb = ps.inputStream.bufferedReader().readText().trim()
    return if (kb.isEmpty()) 0 else kb.toLong() / 1024
}

/**
 * A child JVM with -Xmx256m does what a service does: it has a direct buffer of 64 MB and 50 more threads.
 * Then it prints the heap, and the memory of the full process from the operating system (the command ps).
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        println("the heap is full, as after some hours of work (-XX:+AlwaysPreTouch):")
        Jvm.run(listOf("-Xmx256m", "-Xms256m", "-XX:+AlwaysPreTouch"), "workbench.memory.l06.FootprintDemoKt", "child")
        println("the heap is almost empty, as after the start:")
        Jvm.run(listOf("-Xmx256m", "-Xms256m"), "workbench.memory.l06.FootprintDemoKt", "child")
        return
    }
    val direct = ByteBuffer.allocateDirect(64 * MB)
    val never = CountDownLatch(1)
    repeat(50) { thread(isDaemon = true) { try { never.await() } catch (e: InterruptedException) { } } }
    println("  largest heap          %4d MB".format(Runtime.getRuntime().maxMemory() / MB))
    println("  direct buffer         %4d MB".format(direct.capacity() / MB))
    println("  live threads          %4d".format(ManagementFactory.getThreadMXBean().threadCount))
    println("  process, from the OS  %4d MB".format(residentMb(ProcessHandle.current().pid())))
}

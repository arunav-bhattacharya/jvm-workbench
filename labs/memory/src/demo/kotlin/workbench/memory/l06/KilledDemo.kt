package workbench.memory.l06

import java.nio.ByteBuffer
import kotlin.concurrent.thread

private const val LIMIT_MB = 256L

@Volatile private var garbage: Any? = null

/** The work: 60 MB of data that stays, a direct buffer of 64 MB, and 8 GB of garbage. */
private fun work() {
    Runtime.getRuntime().addShutdownHook(thread(start = false) { println("  program: the shutdown hook runs") })
    val direct = ByteBuffer.allocateDirect(64 * 1024 * 1024)
    val live = List(60) { ByteArray(1024 * 1024 - 16) }
    repeat(80_000) { garbage = ByteArray(100 * 1024) }
    println("  program: the work is done, ${live.size} MB of arrays and a buffer of ${direct.capacity() / 1024 / 1024} MB")
}

/**
 * Plays the kernel of a container. It starts a JVM, reads the memory of the process, and kills the process when it is
 * over a limit of 256 MB. The same work runs with three sizes of the heap.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) return work()
    for (heap in listOf("-Xmx256m", "-Xmx128m", "-Xmx48m")) {
        println("limit $LIMIT_MB MB for the process, $heap")
        val jvm = ProcessBuilder(ProcessHandle.current().info().command().orElse("java"), heap, "-XX:+UseG1GC",
            "-cp", System.getProperty("java.class.path"), "workbench.memory.l06.KilledDemoKt", "work").inheritIO().start()
        var largest = 0L
        while (jvm.isAlive) {
            largest = maxOf(largest, residentMb(jvm.pid()))
            if (largest > LIMIT_MB) jvm.destroyForcibly()                  // SIGKILL, the signal of the OOM killer
            Thread.sleep(20)
        }
        println("  kernel:  exit code ${jvm.waitFor()}, the process had $largest MB")
    }
}

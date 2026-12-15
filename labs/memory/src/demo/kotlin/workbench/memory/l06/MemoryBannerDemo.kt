package workbench.memory.l06

import java.lang.management.ManagementFactory

/** One line for the start of a service: what the JVM believes about its memory and its processors. */
fun main() {
    val os = ManagementFactory.getOperatingSystemMXBean() as com.sun.management.OperatingSystemMXBean
    println("memory %,d MB, processors %d, largest heap %,d MB".format(
        os.totalMemorySize shr 20,
        Runtime.getRuntime().availableProcessors(),
        Runtime.getRuntime().maxMemory() shr 20))
}

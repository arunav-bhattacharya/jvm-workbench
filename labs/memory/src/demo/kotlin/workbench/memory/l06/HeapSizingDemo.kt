package workbench.memory.l06

import com.sun.management.HotSpotDiagnosticMXBean
import workbench.memory.Jvm
import java.lang.management.ManagementFactory

/**
 * Shows the largest heap that the JVM takes for a memory limit, with and without -XX:MaxRAMPercentage.
 * -XX:MaxRAM is in the place of a container limit here. JDK 27 ignores this flag.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        val hotspot = ManagementFactory.getPlatformMXBean(HotSpotDiagnosticMXBean::class.java)
        val max = hotspot.getVMOption("MaxHeapSize").value.toLong()
        val small = hotspot.getVMOption("UseCompressedOops").value.toBoolean()
        println("heap %,6d MB, references of %d bytes".format(max shr 20, if (small) 4 else 8))
        return
    }
    if (Runtime.version().feature() >= 27) {
        println("JDK 27 ignores -XX:MaxRAM. Use JDK 21 or 25, or a container with a memory limit.")
        return
    }
    for (limit in listOf("256m", "1g", "2g", "4g", "64g")) {
        for (percent in listOf(25, 75)) {                                  // 25 is the default
            val flags = listOf("-XX:MaxRAM=$limit", "-XX:MaxRAMPercentage=$percent")
            println("limit %-4s %d%% -> %s".format(limit, percent, Jvm.lines(flags, "workbench.memory.l06.HeapSizingDemoKt", "child").last()))
        }
    }
}

package workbench.memory.l05

import workbench.memory.Jvm
import workbench.memory.l04.serviceLoad
import java.lang.management.ManagementFactory

private fun report() {
    for (gc in ManagementFactory.getGarbageCollectorMXBeans()) {
        println("  ${gc.name}: ${gc.collectionCount} times, ${gc.collectionTime} ms")
    }
}

/** A program that reports its own collector, after one second of service load. Each case is a child JVM. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        serviceLoad(1.0, 0.30)
        return report()
    }
    for (gc in listOf("-XX:+UseG1GC", "-XX:+UseZGC", "-XX:+UseShenandoahGC")) {
        println(gc)
        Jvm.lines(listOf(gc, "-Xmx512m"), "workbench.memory.l05.GcReportDemoKt", "load").forEach(::println)
    }
}

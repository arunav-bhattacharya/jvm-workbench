package workbench.memory.l05;

import workbench.memory.Jvm;
import workbench.memory.l04.ServiceLoad;

import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.util.List;

/** A program that reports its own collector, after one second of service load. Each case is a child JVM. */
public class GcReportDemo {
    static void report() {
        for (GarbageCollectorMXBean gc : ManagementFactory.getGarbageCollectorMXBeans()) {
            System.out.printf("  %s: %d times, %d ms%n", gc.getName(), gc.getCollectionCount(), gc.getCollectionTime());
        }
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            ServiceLoad.run(1, 0.30);
            report();
            return;
        }
        for (String gc : List.of("-XX:+UseG1GC", "-XX:+UseZGC", "-XX:+UseShenandoahGC")) {
            System.out.println(gc);
            Jvm.lines(List.of(gc, "-Xmx512m"), GcReportDemo.class.getName(), "load").forEach(System.out::println);
        }
    }
}

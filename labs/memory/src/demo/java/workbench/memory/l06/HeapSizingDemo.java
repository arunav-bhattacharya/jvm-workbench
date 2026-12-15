package workbench.memory.l06;

import com.sun.management.HotSpotDiagnosticMXBean;
import workbench.memory.Jvm;

import java.lang.management.ManagementFactory;
import java.util.List;

/**
 * Shows the largest heap that the JVM takes for a memory limit, with and without -XX:MaxRAMPercentage.
 * -XX:MaxRAM is in the place of a container limit here. JDK 27 ignores this flag.
 */
public class HeapSizingDemo {
    public static void main(String[] args) {
        if (args.length > 0) {
            var hotspot = ManagementFactory.getPlatformMXBean(HotSpotDiagnosticMXBean.class);
            long max = Long.parseLong(hotspot.getVMOption("MaxHeapSize").getValue());
            boolean small = Boolean.parseBoolean(hotspot.getVMOption("UseCompressedOops").getValue());
            System.out.printf("heap %,6d MB, references of %d bytes%n", max >> 20, small ? 4 : 8);
            return;
        }
        if (Runtime.version().feature() >= 27) {
            System.out.println("JDK 27 ignores -XX:MaxRAM. Use JDK 21 or 25, or a container with a memory limit.");
            return;
        }
        for (String limit : List.of("256m", "1g", "2g", "4g", "64g")) {
            for (String percent : List.of("-XX:MaxRAMPercentage=25", "-XX:MaxRAMPercentage=75")) {     // 25 is the default
                String result = Jvm.lines(List.of("-XX:MaxRAM=" + limit, percent), HeapSizingDemo.class.getName(), "child").getLast();
                System.out.printf("limit %-4s %s%% -> %s%n", limit, percent.substring(percent.length() - 2), result);
            }
        }
    }
}

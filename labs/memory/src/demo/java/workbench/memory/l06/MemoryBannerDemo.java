package workbench.memory.l06;

import java.lang.management.ManagementFactory;

/** One line for the start of a service: what the JVM believes about its memory and its processors. */
public class MemoryBannerDemo {
    public static void main(String[] args) {
        var os = (com.sun.management.OperatingSystemMXBean) ManagementFactory.getOperatingSystemMXBean();
        System.out.printf("memory %,d MB, processors %d, largest heap %,d MB%n",
                os.getTotalMemorySize() >> 20,
                Runtime.getRuntime().availableProcessors(),
                Runtime.getRuntime().maxMemory() >> 20);
    }
}

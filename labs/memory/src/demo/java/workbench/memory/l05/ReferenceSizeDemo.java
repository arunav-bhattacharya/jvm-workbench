package workbench.memory.l05;

import com.sun.management.ThreadMXBean;
import workbench.memory.Jvm;

import java.lang.management.ManagementFactory;
import java.util.List;

/** The size of one Thumbnail with the 4-byte references of G1 and with the 8-byte references of ZGC. */
public class ReferenceSizeDemo {
    /** The same class as in the lesson on object layout. Two of its six fields are references. */
    static class Thumbnail {
        boolean cached;
        byte format;
        int width;
        long createdAtMillis;
        String name;
        byte[] pixels;
    }

    static volatile Object sink;

    static void measure() {
        ThreadMXBean thread = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        for (int i = 0; i < 20_000; i++) sink = new Thumbnail();   // load the class first
        thread.getCurrentThreadAllocatedBytes();
        long before = thread.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < 10_000; i++) sink = new Thumbnail();
        long bytes = thread.getCurrentThreadAllocatedBytes() - before;
        System.out.printf("10,000 thumbnails: %,d bytes, %d for each%n", bytes, bytes / 10_000);
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            measure();
            return;
        }
        for (List<String> flags : List.of(List.of("-XX:+UseG1GC"), List.of("-XX:+UseShenandoahGC"), List.of("-XX:+UseZGC"),
                List.of("-XX:+UseZGC", "-XX:+UseCompactObjectHeaders"))) {
            System.out.printf("%-46s %s%n", String.join(" ", flags), Jvm.lines(flags, ReferenceSizeDemo.class.getName(), "measure").getLast());
        }
    }
}

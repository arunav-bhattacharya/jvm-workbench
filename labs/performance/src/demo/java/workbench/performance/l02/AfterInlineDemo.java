package workbench.performance.l02;

import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.List;

/**
 * Counts the bytes that one call puts on the heap. range() makes a small object, and spread() needs only two numbers of it.
 * The second JVM may not copy range() into spread(), so C2 cannot see what happens to the object.
 */
public class AfterInlineDemo {
    record Range(long low, long high) { }                            // the reading time in seconds, slow and quick reader

    static Range range(long words) { return new Range(words * 60 / 300, words * 60 / 200); }

    static long spread(long words) {
        Range r = range(words);
        return r.high() - r.low();
    }

    static void count(String name) {
        ThreadMXBean threads = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        long sum = 0;
        for (int i = 0; i < 200_000; i++) sum += spread(i);          // warm up: C2 compiles spread()
        long before = threads.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < 1_000_000; i++) sum += spread(i);
        long bytes = threads.getCurrentThreadAllocatedBytes() - before;
        System.out.printf("%-24s %5.1f bytes a call   (sum %d)%n", name, bytes / 1_000_000.0, sum);
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { count("range() not inlined"); return; }
        count("range() inlined");
        String java = ProcessHandle.current().info().command().orElse("java");
        new ProcessBuilder(List.of(java, "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*AfterInline*::range",
                "-cp", System.getProperty("java.class.path"), AfterInlineDemo.class.getName(), "child")).inheritIO().start().waitFor();
    }
}

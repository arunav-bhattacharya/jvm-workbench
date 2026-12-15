package workbench.functional.l08.demo;

import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Supplier;
import java.util.stream.IntStream;

/** The JDK has no persistent list, so a new version is a copy of the full list. */
public class OneMoreStepJava {
    private static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();
    static Object kept;   // keeps each result, so the JIT cannot remove the work

    /** The mean of the bytes that this thread makes for one call. */
    static long bytesOf(Supplier<Object> block) {
        for (int i = 0; i < 2_000; i++) kept = block.get();
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < 1_000; i++) kept = block.get();
        return (THREADS.getCurrentThreadAllocatedBytes() - before) / 1_000;
    }

    static List<String> adding(List<String> steps, String step) {
        List<String> copy = new ArrayList<>(steps.size() + 1);
        copy.addAll(steps);
        copy.add(step);
        return copy;
    }

    public static void main(String[] args) {
        for (int size : new int[] {10, 1_000, 100_000}) {
            List<String> steps = IntStream.range(0, size).mapToObj(i -> "step " + i).toList();
            System.out.printf(Locale.ROOT, "%,7d steps: copy %,8d bytes%n", size, bytesOf(() -> adding(steps, "bake")));
        }
    }
}

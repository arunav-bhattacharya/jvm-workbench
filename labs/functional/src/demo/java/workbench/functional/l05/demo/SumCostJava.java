package workbench.functional.l05.demo;

import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.function.LongSupplier;
import java.util.stream.IntStream;

/** The same sum with Java streams. The bytes are those of the main thread only. */
public class SumCostJava {
    record Batch(int grams, boolean golden) {}

    static final List<Batch> BATCHES = IntStream.range(0, 1_000_000).mapToObj(i -> new Batch(200 + i % 500, i % 5 < 3)).toList();
    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();

    /** 100 runs so that the JIT compiler knows the code, and then 21 runs: the median time, and the bytes of one run. */
    static void measure(String name, LongSupplier sum) {
        for (int i = 0; i < 100; i++) sum.getAsLong();
        long[] nanos = new long[21];
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < nanos.length; i++) { long start = System.nanoTime(); sum.getAsLong(); nanos[i] = System.nanoTime() - start; }
        long bytes = (THREADS.getCurrentThreadAllocatedBytes() - before) / nanos.length;
        Arrays.sort(nanos);
        System.out.printf(Locale.ROOT, "%-30s %6.2f ms  %,11d bytes  sum %,d%n", name, nanos[10] / 1e6, bytes, sum.getAsLong());
    }

    public static void main(String[] args) {
        measure("for loop", () -> { long sum = 0; for (Batch b : BATCHES) if (b.golden()) sum += b.grams(); return sum; });
        measure("stream: mapToLong, sum", () -> BATCHES.stream().filter(Batch::golden).mapToLong(Batch::grams).sum());
        measure("stream: map, reduce", () -> BATCHES.stream().filter(Batch::golden).map(b -> (long) b.grams()).reduce(0L, Long::sum));
        measure("parallelStream: mapToLong, sum", () -> BATCHES.parallelStream().filter(Batch::golden).mapToLong(Batch::grams).sum());
    }
}

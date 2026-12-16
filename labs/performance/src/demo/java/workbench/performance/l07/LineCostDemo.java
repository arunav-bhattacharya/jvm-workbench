package workbench.performance.l07;

import java.lang.management.ManagementFactory;
import java.util.function.ToLongFunction;
import java.util.regex.Pattern;

/** Counts the bytes of each suspect line of the report step alone, with the counter that the JVM has for each thread. */
public class LineCostDemo {
    static final com.sun.management.ThreadMXBean THREADS = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
    static long sink;                                                 // each result goes here, so C2 cannot drop the work

    static double bytesPerCall(ToLongFunction<ReportVariants.Document> line, ReportVariants.Document[] ds) {
        double best = Double.MAX_VALUE;
        for (int round = 0; round < 10; round++) {                    // the first rounds are the warm-up; keep the best one
            long before = THREADS.getCurrentThreadAllocatedBytes();
            for (int i = 0; i < 100_000; i++) sink += line.applyAsLong(ds[i & 4095]);
            best = Math.min(best, (THREADS.getCurrentThreadAllocatedBytes() - before) / 100_000.0);
        }
        return best;
    }

    public static void main(String[] args) {
        ReportVariants.Document[] ds = ReportVariants.documents(4_096);
        System.out.printf("compile the pattern  %6.0f bytes%n",
                bytesPerCall(d -> Pattern.compile("^[a-z]{2}$").matcher(d.language()).matches() ? 1 : 0, ds));
        System.out.printf("split the text       %6.0f bytes%n",
                bytesPerCall(d -> d.text().split(" ").length, ds));
        System.out.printf("format the log line  %6.0f bytes%n",
                bytesPerCall(d -> String.format("document %s language=%s words=%d seconds=%d", d.id(), d.language(), 12L, 4L).length(), ds));
        System.out.printf("the full step        %6.0f bytes%n", bytesPerCall(ReportVariants::slow, ds));
    }
}

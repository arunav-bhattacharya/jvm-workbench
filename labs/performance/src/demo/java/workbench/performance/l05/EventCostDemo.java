package workbench.performance.l05;

import com.sun.management.ThreadMXBean;
import jdk.jfr.Recording;

import java.lang.management.ManagementFactory;
import java.util.Arrays;

/** Measures one StoreCallEvent around no work at all: first nobody records, then a recording is on. */
public class EventCostDemo {
    static int filled = 0;                                            // how often the fields were worked out

    static void record(int doc) {
        StoreCallEvent event = new StoreCallEvent();
        event.begin();
        event.end();
        if (event.shouldCommit()) {
            event.shelf = "shelf-1";
            event.words = ReportWorkload.countWords("page " + doc + " of the weekly report on rain");
            event.found = true;
            event.commit();
            filled++;
        }
    }

    static void measure(String name) {
        ThreadMXBean threads = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        for (int i = 0; i < 200_000; i++) record(i);                  // warm up
        long[] nanos = new long[11];
        filled = 0;
        long bytes = threads.getCurrentThreadAllocatedBytes();
        for (int round = 0; round < nanos.length; round++) {
            long t0 = System.nanoTime();
            for (int i = 0; i < 100_000; i++) record(i);
            nanos[round] = System.nanoTime() - t0;
        }
        bytes = threads.getCurrentThreadAllocatedBytes() - bytes;
        Arrays.sort(nanos);
        System.out.printf("%-16s %7.1f ns   %5.0f bytes   fields filled %,d times of 1,100,000%n",
                name, nanos[5] / 100_000.0, bytes / 1_100_000.0, filled);
    }

    public static void main(String[] args) {
        measure("nobody records");
        try (Recording recording = new Recording()) {
            recording.enable("workbench.StoreCall");
            recording.start();
            measure("recording on");
        }
    }
}

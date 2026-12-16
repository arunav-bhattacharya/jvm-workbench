package workbench.performance.l07;

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordingFile;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

/**
 * Do the slow calls wait for the garbage collector? Four threads run the slow report step for 3 seconds in a JVM with
 * 256 MB. The demo writes down the start and the end of each call over 0.5 ms, and compares them with the GC pauses of JFR.
 */
public class PauseDemo {
    record Span(Instant start, Instant end) {
        boolean meets(Span other) { return start.isBefore(other.end) && other.start.isBefore(end); }
    }

    static void child() throws Exception {
        ReportVariants.Document[] ds = ReportVariants.documents(4_096);
        List<List<Span>> slow = new ArrayList<>();
        Path file = Files.createTempFile("pauses", ".jfr");
        long[] calls = new long[4];
        try (Recording recording = new Recording()) {
            recording.enable("jdk.GCPhasePause").withoutThreshold();
            recording.start();
            long end = System.nanoTime() + 3_000_000_000L;
            List<Thread> threads = new ArrayList<>();
            for (int t = 0; t < 4; t++) {
                int id = t;
                List<Span> mine = new ArrayList<>();
                slow.add(mine);
                Thread thread = new Thread(() -> {
                    long sum = 0, n = 0;
                    for (int i = id; System.nanoTime() < end; i++, n++) {
                        long t0 = System.nanoTime();
                        sum += ReportVariants.slow(ds[i & 4095]);
                        long nanos = System.nanoTime() - t0;
                        if (nanos > 500_000) {                        // rare, so this adds almost no garbage
                            Instant now = Instant.now();
                            mine.add(new Span(now.minusNanos(nanos), now));
                        }
                    }
                    calls[id] = n;
                    if (sum == 42) System.out.println();
                });
                thread.start();
                threads.add(thread);
            }
            for (Thread thread : threads) thread.join();
            recording.dump(file);
        }
        List<Span> pauses = new ArrayList<>();
        for (RecordedEvent e : RecordingFile.readAllEvents(file)) pauses.add(new Span(e.getStartTime(), e.getEndTime()));
        Files.delete(file);
        List<Span> all = slow.stream().flatMap(List::stream).toList();
        long met = all.stream().filter(call -> pauses.stream().anyMatch(call::meets)).count();
        System.out.printf("%,d calls, %d GC pauses%n", calls[0] + calls[1] + calls[2] + calls[3], pauses.size());
        System.out.printf("calls over 0.5 ms: %d, and %d of them met a GC pause%n", all.size(), met);
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { child(); return; }
        String java = ProcessHandle.current().info().command().orElse("java");
        new ProcessBuilder(java, "-Xmx256m", "-Xlog:jfr+startup=off", "-cp", System.getProperty("java.class.path"),
                PauseDemo.class.getName(), "child").inheritIO().start().waitFor();
    }
}

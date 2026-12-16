package workbench.performance.l06;

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Arrays;
import java.util.Map;
import java.util.TreeMap;

/**
 * One thread writes reports: it asks the document store, which sleeps for 8 ms, and then it works on the answer.
 * A CPU profile and a wall profile of the same 4 seconds say different things about it.
 */
public class CpuOrWallDemo {
    static void askStore() throws InterruptedException { Thread.sleep(8); }

    static long work(SlowReport.Document[] ds, int i) {
        long sum = 0;
        for (int k = 0; k < 1_000; k++) sum += SlowReport.readingSeconds(ds[(i + k) & 4095]);
        return sum;
    }

    static void reports(long until) {
        SlowReport.Document[] ds = SlowReport.documents(4_096);
        long sum = 0;
        try {
            for (int i = 0; System.nanoTime() < until; i++) { askStore(); sum += work(ds, i); }
        } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        if (sum == 42) System.out.println();
    }

    static String stepOf(java.util.stream.Stream<String> methods) {   // the first method of ours, from the top
        return methods.filter(m -> m.equals("askStore") || m.equals("work")).findFirst().orElse("other");
    }

    static void print(String name, Map<String, Integer> steps) {
        int all = steps.values().stream().mapToInt(Integer::intValue).sum();
        System.out.printf("%-5s", name);
        steps.forEach((step, n) -> System.out.printf("  %s %d%%", step, Math.round(100.0 * n / all)));
        System.out.printf("   (%d samples)%n", all);
    }

    public static void main(String[] args) throws Exception {
        Map<String, Integer> cpu = new TreeMap<>(), wall = new TreeMap<>();
        Path file = Files.createTempFile("wall", ".jfr");
        try (Recording recording = new Recording()) {
            recording.enable("jdk.ExecutionSample").withPeriod(Duration.ofMillis(10));   // only threads that run
            recording.start();
            Thread reports = new Thread(() -> reports(System.nanoTime() + 4_000_000_000L), "reports");
            reports.start();
            while (reports.isAlive()) {
                Thread.sleep(10);
                StackTraceElement[] stack = reports.getStackTrace();                     // in each state: running, asleep, waiting
                if (stack.length > 0) wall.merge(stepOf(Arrays.stream(stack).map(StackTraceElement::getMethodName)), 1, Integer::sum);
            }
            recording.dump(file);
        }
        for (var e : RecordingFile.readAllEvents(file)) {
            if (e.getEventType().getName().equals("jdk.ExecutionSample") && "reports".equals(e.getThread("sampledThread").getJavaName()))
                cpu.merge(stepOf(e.getStackTrace().getFrames().stream().map(f -> f.getMethod().getName())), 1, Integer::sum);
        }
        Files.delete(file);
        print("cpu", cpu);
        print("wall", wall);
    }
}

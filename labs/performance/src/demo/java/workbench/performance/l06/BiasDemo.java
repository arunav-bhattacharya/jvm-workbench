package workbench.performance.l06;

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordingFile;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Two profilers look at the same threads at the same time. Both find String.split. Which method is on top of the stack then?
 * getStackTrace() sees a thread only where it can stop. JFR notes the place where the thread was.
 */
public class BiasDemo {
    /** Counts the top method of each stack that has String.split in it. The list has the top first. */
    static void count(List<String> stack, Map<String, Integer> tops) {
        if (stack.contains("java.lang.String.split")) tops.merge(stack.getFirst(), 1, Integer::sum);
    }

    static void print(String name, Map<String, Integer> tops) {
        int all = tops.values().stream().mapToInt(Integer::intValue).sum();
        System.out.printf("%s, %d samples in split:%n", name, all);
        tops.entrySet().stream().sorted(Map.Entry.<String, Integer>comparingByValue().reversed()).limit(3)
                .forEach(e -> System.out.printf("  %5.1f%%  %s%n", 100.0 * e.getValue() / all, e.getKey()));
    }

    public static void main(String[] args) throws Exception {
        Map<String, Integer> byHand = new HashMap<>(), byJfr = new HashMap<>();
        Path file = Files.createTempFile("bias", ".jfr");
        try (Recording recording = new Recording()) {
            recording.enable("jdk.ExecutionSample").withPeriod(Duration.ofMillis(10));
            recording.start();
            Thread work = new Thread(() -> {
                try { SlowReport.hammer(4, System.nanoTime() + 5_000_000_000L); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            });
            work.start();
            while (work.isAlive()) {
                Thread.sleep(10);
                for (Thread t : Thread.getAllStackTraces().keySet()) {
                    if (!t.getName().startsWith("report-")) continue;
                    count(Arrays.stream(t.getStackTrace()).map(f -> f.getClassName() + "." + f.getMethodName()).toList(), byHand);
                }
            }
            recording.dump(file);
        }
        for (var e : RecordingFile.readAllEvents(file)) {
            if (e.getEventType().getName().equals("jdk.ExecutionSample"))
                count(e.getStackTrace().getFrames().stream().map(f -> f.getMethod().getType().getName() + "." + f.getMethod().getName()).toList(), byJfr);
        }
        Files.delete(file);
        print("getStackTrace()", byHand);
        print("JFR", byJfr);
    }
}

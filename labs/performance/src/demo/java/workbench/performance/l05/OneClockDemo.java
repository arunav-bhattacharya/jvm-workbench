package workbench.performance.l05;

import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordedThread;
import jdk.jfr.consumer.RecordingFile;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Set;

/**
 * Finds the longest wait for the archive lock in the recording of JfrDemo. Then it prints all that happened at the same time
 * in the thread that waited and in the thread that had the lock. The start of the wait is 0 ms.
 */
public class OneClockDemo {
    static final Set<String> NAMES = Set.of("workbench.StoreCall", "jdk.JavaMonitorEnter", "jdk.ThreadSleep", "jdk.GarbageCollection");

    static String threadOf(RecordedEvent e) {
        RecordedThread t = e.hasField("eventThread") ? e.getThread("eventThread") : null;
        return t == null || t.getJavaName() == null ? "JVM" : t.getJavaName();
    }

    static double millis(Instant from, Instant to) { return Duration.between(from, to).toNanos() / 1e6; }

    public static void main(String[] args) throws Exception {
        Path file = Path.of(args.length > 0 ? args[0] : "build/perf05.jfr");
        if (!Files.exists(file)) { System.out.println("run JfrDemo first: it writes " + file); return; }
        List<RecordedEvent> events = RecordingFile.readAllEvents(file).stream()
                .filter(e -> NAMES.contains(e.getEventType().getName())).toList();

        RecordedEvent wait = events.stream()
                .filter(e -> e.getEventType().getName().equals("jdk.JavaMonitorEnter") && threadOf(e).startsWith("report-"))
                .max(Comparator.comparing(RecordedEvent::getDuration)).orElseThrow();
        String waiter = threadOf(wait), owner = wait.getThread("previousOwner").getJavaName();
        System.out.printf("%s waited %.1f ms, and %s had the lock before it%n", waiter, millis(wait.getStartTime(), wait.getEndTime()), owner);

        System.out.printf("%8s %8s  %-9s %s%n", "from ms", "to ms", "thread", "event");
        events.stream()
                .filter(e -> e.getEndTime().isAfter(wait.getStartTime()) && e.getStartTime().isBefore(wait.getEndTime()))
                .filter(e -> Set.of(waiter, owner, "JVM").contains(threadOf(e)) || e.getEventType().getName().equals("jdk.GarbageCollection"))
                .sorted(Comparator.comparing(RecordedEvent::getStartTime))
                .forEach(e -> System.out.printf("%8.1f %8.1f  %-9s %s%n", millis(wait.getStartTime(), e.getStartTime()),
                        millis(wait.getStartTime(), e.getEndTime()), threadOf(e), e.getEventType().getName()));
    }
}

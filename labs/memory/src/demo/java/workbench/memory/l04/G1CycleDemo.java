package workbench.memory.l04;

import workbench.memory.Jvm;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Runs the service load for 3 seconds in a child JVM with a tight 256 MB G1 heap, then counts each
 * kind of GC event and prints the first line of each kind. The argument {@code log} prints the first 80 lines of the
 * log, and {@code room} compares four settings with a cache of the same size.
 */
public class G1CycleDemo {
    // "GC(12) Pause Young (Mixed) (G1 Evacuation Pause) ..." -> "Pause Young (Mixed)"
    static final Pattern KIND = Pattern.compile("GC\\(\\d+\\) ((?:Pause \\w+(?: \\((?:Normal|Concurrent Start|Prepare Mixed|Mixed)\\))?)|Concurrent \\w+ Cycle)");

    /** Runs the load in a child JVM. {@code cacheShare} is the part of the heap that the cache may use. */
    static List<String> child(String cacheShare, String... flags) {
        var all = new ArrayList<>(List.of("-XX:+UseG1GC", "-Xlog:gc"));
        all.addAll(List.of(flags));
        return Jvm.lines(all, G1CycleDemo.class.getName(), "load", cacheShare);
    }

    static void room(String cacheShare, String... flags) {
        List<String> log = child(cacheShare, flags);
        System.out.printf("%-34s %3d pauses with an evacuation failure, %d full GCs%n", String.join(" ", flags),
                log.stream().filter(line -> line.contains("(Evacuation Failure")).count(),
                log.stream().filter(line -> line.contains("Pause Full")).count());
    }

    public static void main(String[] args) {
        String mode = args.length > 0 ? args[0] : "";
        if (mode.equals("load")) {
            ServiceLoad.run(3, Double.parseDouble(args[1]));
            return;
        }
        if (mode.equals("room")) {
            room("0.60", "-Xmx256m");                              // the cache may use 154 MB in each of the four cases
            room("0.60", "-Xmx256m", "-XX:MaxGCPauseMillis=20");
            room("0.30", "-Xmx512m");
            room("0.15", "-Xmx1g");
            return;
        }
        List<String> log = child("0.60", "-Xmx256m");
        if (mode.equals("log")) {
            log.stream().limit(80).forEach(System.out::println);
            return;
        }
        Map<String, Integer> counts = new TreeMap<>();
        Map<String, String> firstLine = new LinkedHashMap<>();         // in the order they first happened
        int evacuationFailures = 0;
        for (String line : log) {
            Matcher m = KIND.matcher(line);
            if (!m.find() || line.endsWith("Cycle")) continue;     // skip the "cycle started" half of a pair
            counts.merge(m.group(1), 1, Integer::sum);
            firstLine.putIfAbsent(m.group(1), line);
            if (line.contains("(Evacuation Failure")) evacuationFailures++;   // JDK 25 adds a reason: "(Evacuation Failure: Allocation)"
        }
        counts.forEach((kind, n) -> System.out.printf("%4d x %s%n", n, kind));
        System.out.println(evacuationFailures + " pauses had an evacuation failure");
        System.out.println();
        firstLine.values().forEach(System.out::println);
    }
}

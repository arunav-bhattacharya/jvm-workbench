package workbench.performance.l06;

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordedFrame;
import jdk.jfr.consumer.RecordingFile;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Runs SlowReport for 5 seconds with JFR, and draws a flame graph of the samples, with no other tool.
 * cpu (the default): a sample is a moment when a thread ran. alloc: a sample is memory for new objects, in bytes.
 */
public class FlameDemo {
    static final class Box {
        final String name;
        long total;                                                   // the width: samples here and in all boxes above
        final Map<String, Box> above = new TreeMap<>();               // sorted by name, and not by time
        Box(String name) { this.name = name; }
    }

    /** Adds one stack: each box on the way from the root to the top gets the weight of the sample. */
    static void add(Box root, List<String> stack, long weight) {
        Box box = root;
        box.total += weight;
        for (String frame : stack) {
            box = box.above.computeIfAbsent(frame, Box::new);
            box.total += weight;
        }
    }

    static List<String> stackOf(RecordedEvent e) {
        List<String> stack = new ArrayList<>();
        for (RecordedFrame f : e.getStackTrace().getFrames().reversed())       // JFR has the top first, we want the root first
            stack.add(f.getMethod().getType().getName() + "." + f.getMethod().getName());
        return stack;
    }

    static void draw(Box box, double left, double width, int level, StringBuilder html) {
        if (width < 0.15) return;                                     // too small to see
        String label = box.name.replaceAll("^(?:[a-z0-9_]+\\.)+", "").replace("<", "&lt;");
        html.append(String.format("<div title=\"%s  %,d\" style=\"left:%.3f%%;width:%.3f%%;bottom:%dpx;background:hsl(%d 80%% 72%%)\">%s</div>%n",
                box.name.replace("<", "&lt;"), box.total, left, width, level * 21, 20 + Math.abs(box.name.hashCode() % 35), label));
        for (Box b : box.above.values()) {
            double w = width * b.total / box.total;
            draw(b, left, w, level + 1, html);
            left += w;
        }
    }

    static Box find(Box box, String end) {
        if (box.name.endsWith(end)) return box;
        return box.above.values().stream().map(b -> find(b, end)).filter(b -> b != null).findFirst().orElse(null);
    }

    public static void main(String[] args) throws Exception {
        boolean alloc = args.length > 0 && args[0].equals("alloc");
        String event = alloc ? "jdk.ObjectAllocationSample" : "jdk.ExecutionSample";
        Path jfr = Files.createTempFile("flame", ".jfr");
        try (Recording recording = new Recording()) {
            if (alloc) recording.enable(event).with("throttle", "1000/s");
            else recording.enable(event).withPeriod(Duration.ofMillis(10));
            recording.start();
            SlowReport.hammer(4, System.nanoTime() + 5_000_000_000L);
            recording.dump(jfr);
        }
        Box root = new Box("all");
        Map<String, Long> collapsed = new TreeMap<>();
        int samples = 0;
        for (RecordedEvent e : RecordingFile.readAllEvents(jfr)) {
            if (!e.getEventType().getName().equals(event) || e.getStackTrace() == null) continue;
            String thread = (alloc ? e.getThread() : e.getThread("sampledThread")).getJavaName();
            if (thread == null || !thread.startsWith("report-")) continue;
            List<String> stack = stackOf(e);
            long weight = alloc ? e.getLong("weight") : 1;
            if (alloc) stack.add(e.getClass("objectClass").getName());         // the class of the object is the top box
            add(root, stack, weight);
            collapsed.merge(String.join(";", stack), weight, Long::sum);
            samples++;
        }
        Files.delete(jfr);

        System.out.printf("%,d samples. The boxes on top of readingSeconds:%n", samples);
        Box step = find(root, "SlowReport.readingSeconds");
        long covered = 0;
        for (Box b : step.above.values()) {
            covered += b.total;
            if (100.0 * b.total / root.total >= 1) System.out.printf("  %5.1f%%  %s%n", 100.0 * b.total / root.total, b.name);
        }
        System.out.printf("  %5.1f%%  readingSeconds itself%n", 100.0 * (step.total - covered) / root.total);

        String name = alloc ? "flame-alloc" : "flame-cpu";
        Path text = Path.of("build", name + ".collapsed"), page = Path.of("build", name + ".html");
        Files.write(text, collapsed.entrySet().stream().map(e -> e.getKey() + " " + e.getValue()).toList());
        StringBuilder html = new StringBuilder("<!doctype html><meta charset=utf-8><title>" + name + "</title><style>body{margin:0;height:900px;position:relative;"
                + "font:12px sans-serif}div{position:absolute;box-sizing:border-box;height:20px;overflow:hidden;white-space:nowrap;border:1px solid #fff;padding:2px 3px}</style>\n");
        draw(root, 0, 100, 0, html);
        Files.writeString(page, html);
        System.out.println("stacks as text:  " + text.toAbsolutePath());
        System.out.println("the flame graph: " + page.toAbsolutePath());
    }
}

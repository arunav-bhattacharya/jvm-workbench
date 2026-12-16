package workbench.performance.l03;

import java.util.List;

/**
 * Two word counters with the same code, timed by hand. In one JVM, the order of the two decides the times.
 * Each line of the output comes from a new JVM, which times the counters in the order of the line.
 */
public class OrderDemo {
    interface Counter { long count(String line); }

    static final class First implements Counter {
        public long count(String line) { return words(line); }
    }

    static final class Second implements Counter {                    // the same code, with a different name
        public long count(String line) { return words(line); }
    }

    static long words(String line) {
        long n = 1;
        for (int i = 0; i < line.length(); i++) if (line.charAt(i) == ' ') n++;
        return n;
    }

    static double nanosPerCall(Counter counter, String[] lines) {     // the two counters share this loop
        long sum = 0;
        long t0 = System.nanoTime();
        for (int i = 0; i < 20_000_000; i++) sum += counter.count(lines[i & 1023]);
        long t1 = System.nanoTime();
        if (sum == 42) System.out.println();                          // the result is used
        return (t1 - t0) / 20_000_000.0;
    }

    static void child(String[] order) {
        String[] lines = new String[1024];
        for (int i = 0; i < lines.length; i++) lines[i] = "the report " + i;
        StringBuilder out = new StringBuilder();
        for (String name : order)
            out.append(String.format("%s %6.2f ns   ", name, nanosPerCall(name.equals("First") ? new First() : new Second(), lines)));
        System.out.println(out.toString().stripTrailing());
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { child(args); return; }
        String java = ProcessHandle.current().info().command().orElse("java");
        for (String order : List.of("First Second", "Second First", "First", "Second")) {
            var command = new java.util.ArrayList<>(List.of(java, "-cp", System.getProperty("java.class.path"), OrderDemo.class.getName()));
            command.addAll(List.of(order.split(" ")));
            new ProcessBuilder(command).inheritIO().start().waitFor();
        }
    }
}

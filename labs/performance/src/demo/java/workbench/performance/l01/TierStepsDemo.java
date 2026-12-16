package workbench.performance.l01;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Counts the calls (or the laps of a loop) before each compile. It starts a second JVM with two flags:
 * -XX:+PrintCompilation prints a line for each compile, and -Xbatch makes the program wait for each compile.
 * The program prints a number before each call, so the last number before a compile line is the call that started it.
 * Each argument is one more flag for the second JVM, for example -XX:CompileThreshold=3000.
 */
public class TierStepsDemo {
    record Doc(long words) { }

    static long seconds(long words) { return (words * 60 + 237) / 238; }                 // no branch, no call

    static long checked(long words) {                                                    // one branch
        if (words <= 0) return 0;
        return (words * 60 + 237) / 238;
    }

    static long scanBook(int lines) {                                                    // one call, one long loop
        long total = 0;
        for (int i = 1; i <= lines; i++) {
            if (i % 1024 == 0) System.out.println("#" + i);
            total += i ^ (i >>> 3);
        }
        return total;
    }

    static void child() {
        Doc doc = new Doc(1_234);
        long sum = 0;
        for (int i = 1; i <= 8_000; i++) { System.out.println("#" + i); sum += doc.words(); }
        for (int i = 1; i <= 8_000; i++) { System.out.println("#" + i); sum += seconds(i); }
        for (int i = 1; i <= 8_000; i++) { System.out.println("#" + i); sum += checked(i); }
        sum += scanBook(200_000);
        System.out.println("sum " + sum);
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0 && args[0].equals("child")) { child(); return; }
        String java = ProcessHandle.current().info().command().orElse("java");
        List<String> cmd = new ArrayList<>(List.of(java, "-Xbatch", "-XX:+PrintCompilation"));
        cmd.addAll(List.of(args));
        cmd.addAll(List.of("-cp", System.getProperty("java.class.path"), TierStepsDemo.class.getName(), "child"));
        Process p = new ProcessBuilder(cmd).start();
        Pattern compile = Pattern.compile("( |%)....\\s(\\d)\\s+\\S*TierStepsDemo\\S*::(words|seconds|checked|scanBook) .*bytes\\)$");
        Map<String, String> steps = new LinkedHashMap<>();
        String last = "";
        try (var out = p.inputReader()) {
            for (String line; (line = out.readLine()) != null; ) {
                if (line.startsWith("#")) { last = line.substring(1); continue; }
                Matcher m = compile.matcher(line);
                if (!m.find()) continue;
                boolean loop = m.group(3).equals("scanBook");
                if (loop && m.group(1).equals(" ")) continue;                            // keep the loop compiles only
                steps.merge(m.group(3), "tier %s at %s %,d".formatted(m.group(2), loop ? "lap" : "call", Long.parseLong(last)),
                        (a, b) -> a + ", " + b);
            }
        }
        p.waitFor();
        steps.forEach((method, text) -> System.out.printf("%-9s %s%n", method, text));
    }
}

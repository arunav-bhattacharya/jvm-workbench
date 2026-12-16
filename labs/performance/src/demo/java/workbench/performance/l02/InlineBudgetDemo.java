package workbench.performance.l02;

import java.util.List;

/**
 * Asks C2 about one check at three call sites. The check is 49 bytes of bytecode, and the sites differ only in one thing:
 * how many calls of the caller reach them. Each line comes from a second JVM with -XX:+PrintInlining.
 */
public class InlineBudgetDemo {
    static final long MAX_WORDS = 10_000_000L;

    static long check(long words) {                                  // 49 bytes: the text of the error counts too
        if (words <= 0 || words > MAX_WORDS) {
            throw new IllegalArgumentException(
                    String.format("word count must be between 1 and %d, got %d", MAX_WORDS, words));
        }
        return words;
    }

    static long shortCheck(long words) {                             // 21 bytes: the error is in its own method
        if (words <= 0 || words > MAX_WORDS) throw badWordCount(words);
        return words;
    }

    static IllegalArgumentException badWordCount(long words) {
        return new IllegalArgumentException(
                String.format("word count must be between 1 and %d, got %d", MAX_WORDS, words));
    }

    static long always(long words, int i) { return i + check(words); }
    static long oneInTwo(long words, int i) { return (i & 1) == 0 ? check(words) : i; }
    static long oneInEight(long words, int i) { return (i & 7) == 0 ? check(words) : i; }
    static long shortOneInEight(long words, int i) { return (i & 7) == 0 ? shortCheck(words) : i; }

    static void work(String caller) {
        long sum = 0;
        for (int i = 0; i < 200_000; i++) {
            sum += switch (caller) {
                case "always" -> always(1_234, i);
                case "oneInTwo" -> oneInTwo(1_234, i);
                case "oneInEight" -> oneInEight(1_234, i);
                default -> shortOneInEight(1_234, i);
            };
        }
        System.out.println("sum " + sum);
    }

    // starts the second JVM, and returns what C2 said about the check
    static String ask(String caller) throws Exception {
        String java = ProcessHandle.current().info().command().orElse("java");
        Process p = new ProcessBuilder(List.of(java, "-Xbatch", "-XX:+UnlockDiagnosticVMOptions", "-XX:+PrintInlining",
                "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*::" + caller,
                "-cp", System.getProperty("java.class.path"), InlineBudgetDemo.class.getName(), caller)).start();
        String said = "nothing";
        try (var out = p.inputReader()) {
            for (String line : out.lines().toList())                 // C1 uses other words: "inline", "callee is too large"
                if (line.contains("heck (") && (line.contains("(hot)") || line.contains("too big")))
                    said = line.replaceAll(".*::", "");
        }
        p.waitFor();
        return said;
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { work(args[0]); return; }
        for (String caller : List.of("always", "oneInTwo", "oneInEight", "shortOneInEight"))
            System.out.printf("%-16s %s%n", caller, ask(caller));
    }
}

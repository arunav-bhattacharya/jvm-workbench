package workbench.performance.l02;

import java.util.List;
import java.util.regex.Pattern;

/**
 * Shows what C2 decides about one call, b.millis(), for four mixes of types. Each mix runs in a second JVM with
 * -XX:+PrintInlining, so each one starts with no notes.
 */
public class TypeProfileDemo {
    interface Block { long millis(); }
    record Paragraph(long words) implements Block { public long millis() { return words * 250; } }
    record Heading(long words) implements Block { public long millis() { return 1_000 + words * 400; } }
    record Quote(long words) implements Block { public long millis() { return words * 300; } }

    static long readingMillis(Block[] blocks) {
        long sum = 0;
        for (Block b : blocks) sum += b.millis();                    // the call that C2 decides about
        return sum;
    }

    // the numbers of paragraphs, headings and quotes in each document
    record Mix(String name, int paragraphs, int headings, int quotes) { }
    static final List<Mix> MIXES = List.of(new Mix("one type", 1000, 0, 0), new Mix("two types", 500, 500, 0),
            new Mix("three types", 334, 333, 333), new Mix("three, one with 96%", 960, 20, 20));

    static void work(Mix mix) {
        Block[] blocks = new Block[1000];
        for (int i = 0; i < 1000; i++)
            blocks[i] = i < mix.paragraphs ? new Paragraph(i) : i < mix.paragraphs + mix.headings ? new Heading(i) : new Quote(i);
        long sum = 0;
        for (int i = 0; i < 20_000; i++) sum += readingMillis(blocks);
        System.out.println("sum " + sum);
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { work(MIXES.get(Integer.parseInt(args[0]))); return; }
        String java = ProcessHandle.current().info().command().orElse("java");
        for (int m = 0; m < MIXES.size(); m++) {
            System.out.println(MIXES.get(m).name);
            Process p = new ProcessBuilder(List.of(java, "-Xbatch", "-XX:+UnlockDiagnosticVMOptions", "-XX:+PrintInlining",
                    "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*::readingMillis",
                    "-cp", System.getProperty("java.class.path"), TypeProfileDemo.class.getName(), "" + m)).start();
            try (var out = p.inputReader()) {                        // C2 uses the words "(hot)" and "virtual call"
                Pattern words = Pattern.compile("(\\w+::millis) \\(\\d+ bytes\\)\\s+(inline \\(hot\\)|.*virtual call)");
                out.lines().flatMap(l -> words.matcher(l).results()).map(r -> "   " + r.group(1) + "   " + r.group(2))
                   .distinct().forEach(System.out::println);
            }
            p.waitFor();
        }
    }
}

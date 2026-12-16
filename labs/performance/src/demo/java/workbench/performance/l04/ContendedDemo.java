package workbench.performance.l04;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * What does @Contended do for a class of your own? The labs compile with --release 21, and that forbids the internal
 * package of the annotation. So this demo writes a small class to a file, and a new JVM compiles and runs it.
 */
public class ContendedDemo {
    static final String EXPORT = "java.base/jdk.internal.vm.annotation=ALL-UNNAMED";
    static final String SOURCE = """
            import jdk.internal.vm.annotation.Contended;
            import org.openjdk.jol.info.ClassLayout;

            public class Counters {
                @Contended volatile long parsed;
                @Contended volatile long written;

                public static void main(String[] args) {
                    var layout = ClassLayout.parseClass(Counters.class);
                    layout.fields().forEach(f -> System.out.printf("  %-7s at offset %d%n", f.name(), f.offset()));
                    System.out.println("  size " + layout.instanceSize() + " bytes");
                }
            }
            """;

    static void run(String... command) throws Exception {
        Process p = new ProcessBuilder(command).redirectErrorStream(true).start();
        try (var out = p.inputReader()) {                             // JOL and the JVM print warnings: leave them out
            out.lines().filter(line -> line.startsWith("  ") || line.startsWith("error:")).forEach(System.out::println);
        }
        p.waitFor();
    }

    public static void main(String[] args) throws Exception {
        Path folder = Files.createTempDirectory("contended"), file = folder.resolve("Counters.java");
        Files.writeString(file, SOURCE);
        Path bin = Path.of(System.getProperty("java.home"), "bin");
        String cp = System.getProperty("java.class.path");
        for (String flag : List.of("", "-XX:-RestrictContended")) {
            System.out.println(flag.isEmpty() ? "with no flag" : "with " + flag);
            List<String> command = new ArrayList<>(List.of(bin.resolve("java").toString(), "-Djol.skipHotspotSAAttach=true",
                    "--add-exports", EXPORT, "-cp", cp));
            if (!flag.isEmpty()) command.add(flag);
            command.add(file.toString());
            run(command.toArray(String[]::new));
        }
        System.out.println("javac with --release 21");
        run(bin.resolve("javac").toString(), "--release", "21", "--add-exports", EXPORT, "-cp", cp, "-d", folder.toString(), file.toString());
    }
}

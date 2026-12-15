package workbench.bytecode.l03;

import java.io.BufferedReader;
import java.util.function.IntUnaryOperator;

/** Two lines with a lambda, each run three times. A child JVM with the class log on shows when the JDK makes a class for them. */
public class FirstUseDemo {
    static IntUnaryOperator delay(int extra) { return s -> s + extra; }
    static IntUnaryOperator early(int less) { return s -> s - less; }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) { child(); return; }
        for (int run = 1; run <= 3; run++) {
            System.out.println("run " + run);
            long start = System.nanoTime();
            IntUnaryOperator later = delay(run);
            long end = System.nanoTime();
            System.out.println("  delay: " + (end - start) / 1_000.0 + " microseconds, 90 -> " + later.applyAsInt(90));
            System.out.println("  early: 90 -> " + early(run).applyAsInt(90));
        }
    }

    /** Runs this class again with the class log, and prints its lines and the lambda classes of it. */
    private static void child() throws Exception {
        Process p = new ProcessBuilder(System.getProperty("java.home") + "/bin/java", "-Xlog:class+load=info:stdout:none",
                "-cp", System.getProperty("java.class.path"), "workbench.bytecode.l03.FirstUseDemo", "child")
                .redirectErrorStream(true).start();
        try (BufferedReader out = p.inputReader()) {
            for (String line; (line = out.readLine()) != null; ) {
                if (line.startsWith("workbench.bytecode.l03.FirstUseDemo$$Lambda")) System.out.println("  load FirstUseDemo$$Lambda");
                else if (line.startsWith("run ") || line.startsWith("  ")) System.out.println(line);
            }
        }
    }
}

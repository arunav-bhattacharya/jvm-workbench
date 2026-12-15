package workbench.bytecode.l01;

import java.io.BufferedReader;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Runs InitPuzzle in a child JVM with the class log on. It prints each load, each verification and each initialization. */
public class StepsLogDemo {
    private static final String PUZZLE = "workbench.bytecode.l01.InitPuzzle";
    private static final Pattern EVENT = Pattern.compile(
            "(Start class verification for: |\\d+ Initializing ')?workbench.bytecode.l01.InitPuzzle\\$(Parent|Child|Limits|Lazy)\\b.*");

    public static void main(String[] args) throws Exception {
        Process p = new ProcessBuilder(
                System.getProperty("java.home") + "/bin/java", "-Xlog:class+load=info,class+init=info:stdout:none",
                "-cp", System.getProperty("java.class.path"), PUZZLE).redirectErrorStream(true).start();
        try (BufferedReader out = p.inputReader()) {
            for (String line; (line = out.readLine()) != null; ) {
                Matcher m = EVENT.matcher(line);
                if (m.matches()) {
                    String kind = m.group(1) == null ? "load" : m.group(1).startsWith("Start") ? "verify" : "initialize";
                    System.out.println("      " + kind + " " + m.group(2));
                } else if (line.matches("\\d\\. .*")) {   // a step of the puzzle
                    System.out.println(line);
                }
            }
        }
    }
}

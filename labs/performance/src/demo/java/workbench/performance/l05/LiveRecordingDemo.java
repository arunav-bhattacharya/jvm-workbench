package workbench.performance.l05;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Starts the report service with no flag for JFR. Then it does what you do in a terminal: it starts a recording in the running
 * JVM with jcmd, copies the data to a file, and stops the recording.
 */
public class LiveRecordingDemo {
    static void jcmd(long pid, String... command) throws Exception {
        List<String> cmd = new ArrayList<>(List.of(Path.of(System.getProperty("java.home"), "bin", "jcmd").toString(), "" + pid));
        cmd.addAll(List.of(command));
        System.out.println("$ jcmd " + pid + " " + String.join(" ", command));
        Process p = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        try (var out = p.inputReader()) {
            out.lines().filter(l -> !l.isBlank() && !l.equals(pid + ":")).forEach(l -> System.out.println("  " + l));
        }
        p.waitFor();
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { ReportWorkload.run(60); return; }
        String java = ProcessHandle.current().info().command().orElse("java");
        Process service = new ProcessBuilder(java, "-cp", System.getProperty("java.class.path"),
                LiveRecordingDemo.class.getName(), "child").inheritIO().start();
        try {
            Thread.sleep(1_500);                                      // the service runs, and nobody records
            String file = Path.of("build", "live.jfr").toAbsolutePath().toString();
            jcmd(service.pid(), "JFR.start", "name=reports", "settings=profile");
            Thread.sleep(2_000);
            jcmd(service.pid(), "JFR.check");
            jcmd(service.pid(), "JFR.dump", "name=reports", "filename=" + file);
            System.out.println("  is the service still alive? " + service.isAlive());
            jcmd(service.pid(), "JFR.stop", "name=reports");
        } finally {
            service.destroy();
        }
    }
}

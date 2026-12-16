package workbench.performance.l08;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Starts FrozenServiceJava in a second JVM, and does what you do in a terminal when a service hangs: three thread dumps with
 * jcmd, 5 seconds apart, and one dump with the virtual threads. Then it stops the service. The files are in build/.
 */
public class TakeDumps {
    static String jcmd(long pid, String... command) throws IOException, InterruptedException {
        List<String> cmd = new ArrayList<>(List.of(Path.of(System.getProperty("java.home"), "bin", "jcmd").toString(), "" + pid));
        cmd.addAll(List.of(command));
        Process p = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        String text = new String(p.getInputStream().readAllBytes());
        p.waitFor();
        return text;
    }

    public static void main(String[] args) throws Exception {
        String java = ProcessHandle.current().info().command().orElse("java");
        Process service = new ProcessBuilder(java, "-cp", System.getProperty("java.class.path"), FrozenServiceJava.class.getName(), "60").start();
        try (var out = service.inputReader()) {
            out.readLine();                                           // the service says that it is ready
            for (int i = 1; i <= 3; i++) {
                Thread.sleep(i == 1 ? 1_000 : 5_000);
                Files.writeString(Path.of("build", "dump-" + i + ".txt"), jcmd(service.pid(), "Thread.print", "-l"));
                System.out.println("jcmd " + service.pid() + " Thread.print -l > build/dump-" + i + ".txt");
            }
            Path all = Path.of("build", "threads.txt").toAbsolutePath();
            jcmd(service.pid(), "Thread.dump_to_file", "-overwrite", all.toString());
            System.out.println("jcmd " + service.pid() + " Thread.dump_to_file -overwrite build/threads.txt");
        } finally {
            service.destroy();
        }
    }
}

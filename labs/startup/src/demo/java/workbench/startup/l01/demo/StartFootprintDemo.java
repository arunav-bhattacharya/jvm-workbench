package workbench.startup.l01.demo;

import java.net.URI;
import java.net.http.HttpRequest;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Starts the service with four sets of flags, sends one request, and then reads its memory in three ways:
 * the objects in the heap, the memory that the JVM asked for (committed), and the pages that are in RAM (RSS).
 */
public class StartFootprintDemo {
    static final String JAVA_HOME = System.getProperty("java.home");

    public static void main(String[] args) throws Exception {
        FirstRequestTimer.warmUpClient();
        System.out.printf("JDK %s, in MB:%n%-36s %9s %15s %14s %5s%n", Runtime.version(),
                "flags", "heap used", "heap committed", "all committed", "RSS");
        row();
        row("-Xms2g");
        row("-Xms2g", "-XX:+AlwaysPreTouch");
        row("-Xmx64m", "-XX:+UseSerialGC");
    }

    static void row(String... flags) throws Exception {
        int port = FirstRequestTimer.freePort();
        List<String> cmd = new ArrayList<>(List.of(Path.of(JAVA_HOME, "bin", "java").toString(), "-XX:NativeMemoryTracking=summary"));
        cmd.addAll(List.of(flags));
        cmd.addAll(List.of("-cp", System.getProperty("java.class.path"), FirstRequestTimer.class.getName(), "--serve", "" + port));
        Process service = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        HttpRequest track = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/track")).build();
        while (!FirstRequestTimer.answers(track)) Thread.sleep(5);

        String pid = "" + service.pid();
        long rssKb = Long.parseLong(run("ps", "-o", "rss=", "-p", pid).trim());       // first: jcmd itself also touches pages
        String jcmd = Path.of(JAVA_HOME, "bin", "jcmd").toString();
        String heap = run(jcmd, pid, "GC.heap_info"), nmt = run(jcmd, pid, "VM.native_memory", "summary");
        long usedKb = 0;
        for (Matcher m = Pattern.compile(", used (\\d+)K").matcher(heap); m.find(); ) usedKb += Long.parseLong(m.group(1));
        System.out.printf("%-36s %9d %15d %14d %5d%n", String.join(" ", flags), usedKb / 1024,
                kb(nmt, "Java Heap \\(reserved=\\d+KB, committed=(\\d+)KB") / 1024, kb(nmt, "Total: reserved=\\d+KB, committed=(\\d+)KB") / 1024,
                rssKb / 1024);
        service.destroy();
        service.waitFor();
    }

    static long kb(String text, String regex) {
        Matcher m = Pattern.compile(regex).matcher(text);
        return m.find() ? Long.parseLong(m.group(1)) : -1;
    }

    static String run(String... cmd) throws Exception {
        Process p = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        return new String(p.getInputStream().readAllBytes());
    }
}

package workbench.startup.l02.demo;

import workbench.startup.l01.demo.FirstRequestTimer;
import workbench.startup.l01.demo.FirstRequestTimer.Start;

import java.net.URI;
import java.net.http.HttpRequest;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Starts the parcel service from a JAR with four setups, 15 times each and in turns: no archive, the archive of the JDK,
 * an AppCDS archive, and an AOT cache (JDK 25). The clock is outside: from the launch to the first 200.
 */
public class ServiceArchiveDemo {
    static final int STARTS = 15;

    public static void main(String[] args) throws Exception {
        Path jar = serviceJar();
        Path jsa = jar.resolveSibling("service.jsa"), aot = jar.resolveSibling("service.aot");
        FirstRequestTimer.warmUpClient();
        Map<String, List<String>> setups = new LinkedHashMap<>();
        setups.put("no archive (-Xshare:off)", List.of("-Xshare:off"));
        setups.put("archive of the JDK", List.of());
        train(jar, "-XX:ArchiveClassesAtExit=" + jsa, 2);
        setups.put("AppCDS archive", List.of("-XX:SharedArchiveFile=" + jsa));
        if (Runtime.version().feature() >= 25) {
            train(jar, "-XX:AOTCacheOutput=" + aot, 2);
            setups.put("AOT cache", List.of("-XX:AOTCache=" + aot));
        }
        measure(jar, setups);
    }

    /** Starts each setup 15 times, in turns, and prints the lowest, the middle and the highest time in ms. */
    static void measure(Path jar, Map<String, List<String>> setups) throws Exception {
        Map<String, List<Start>> starts = new LinkedHashMap<>();
        for (int i = -1; i < STARTS; i++) {                           // the first round is not counted
            for (var setup : setups.entrySet()) {
                Start s = FirstRequestTimer.start(FirstRequestTimer.class, setup.getValue(), jar.toString());
                if (i >= 0) starts.computeIfAbsent(setup.getKey(), k -> new ArrayList<>()).add(s);
            }
        }
        System.out.printf("JDK %s, %d starts each, in ms%n%-28s %22s %16s%n", Runtime.version(), STARTS, "", "launch to first 200", "first request");
        starts.forEach((name, s) -> {
            double[] first = s.stream().mapToDouble(Start::first200).sorted().toArray();
            double[] alone = s.stream().mapToDouble(Start::firstRequest).sorted().toArray();
            System.out.printf("%-28s %6.0f %7.0f %7.0f %16.1f%n", name, first[0], first[STARTS / 2], first[STARTS - 1], alone[STARTS / 2]);
        });
    }

    /** The training run: start the service with the flag, send some requests, and stop it. The JVM writes the file at its exit. */
    static void train(Path jar, String flag, int requests) throws Exception {
        int port = FirstRequestTimer.freePort();
        Process service = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(), flag,
                "-cp", jar.toString(), FirstRequestTimer.class.getName(), "--serve", "" + port).redirectErrorStream(true).start();
        var lines = service.inputReader();
        for (String l = lines.readLine(); l != null && !l.contains("started in"); ) l = lines.readLine();
        HttpRequest track = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/track")).build();
        for (int i = 0; i < requests; i++) FirstRequestTimer.answers(track);
        service.toHandle().destroy();                                 // SIGTERM, as a server gets it
        lines.lines().forEach(l -> { });
        service.waitFor();
    }

    static Path serviceJar() throws Exception {
        Path classes = Path.of(ArchiveLadder.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Path dir = classes.getParent().getParent().getParent().resolve("boot02");
        Files.createDirectories(dir);
        return ArchiveLadder.packJar(classes, dir.resolve("service.jar"));
    }
}

package workbench.startup.l02.demo;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;

/**
 * One AOT cache, and ten starts. Nine of them are a little different from the training run (JDK 25 or later).
 * For each start, the table shows how many classes came from the cache. The last two lines use a second cache,
 * from a training run with ZGC.
 */
public class CacheFitDemo {
    public static void main(String[] args) throws Exception {
        Path jar = ServiceArchiveDemo.serviceJar(), aot = jar.resolveSibling("fit.aot"), zgc = jar.resolveSibling("fit-zgc.aot");
        Path moved = Files.createDirectories(jar.resolveSibling("moved")).resolve("service.jar");
        Files.copy(jar, moved, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.COPY_ATTRIBUTES);
        Path other = Files.copy(jar, jar.resolveSibling("other.jar"), StandardCopyOption.REPLACE_EXISTING);
        run(List.of("-XX:AOTCacheOutput=" + aot), jar.toString());
        run(List.of("-XX:AOTCacheOutput=" + zgc, "-XX:+UseZGC"), jar.toString());

        System.out.printf("JDK %s%n%-38s %14s%n", Runtime.version(), "the start", "from the cache");
        row("the same as in training", aot, jar.toString());
        row("-XX:+UseSerialGC", aot, jar.toString(), "-XX:+UseSerialGC");
        row("-XX:+UseZGC", aot, jar.toString(), "-XX:+UseZGC");
        row("-Xmx40g", aot, jar.toString(), "-Xmx40g");
        row("one more JAR at the end", aot, jar + java.io.File.pathSeparator + other);
        row("one more JAR at the front", aot, other + java.io.File.pathSeparator + jar);
        row("the JAR in another folder", aot, moved.toString());
        row("--add-modules jdk.compiler", aot, jar.toString(), "--add-modules", "jdk.compiler");
        row("a debugger", aot, jar.toString(), "-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=0");
        row("a wrong file name", jar.resolveSibling("nope.aot"), jar.toString());
        row("trained and started with ZGC", zgc, jar.toString(), "-XX:+UseZGC");
        row("trained with ZGC, started without", zgc, jar.toString());
    }

    static void row(String change, Path aot, String classPath, String... flags) throws Exception {
        List<String> all = new ArrayList<>(List.of(flags));
        all.addAll(List.of("-XX:AOTCache=" + aot, "-Xlog:class+load"));
        long cached = run(all, classPath).stream().filter(l -> l.contains(" source: shared objects file")).count();
        System.out.printf("%-38s %14d%n", change, cached);
    }

    static List<String> run(List<String> flags, String classPath) throws Exception {
        return ArchiveLadder.run(flags, List.of("-cp", classPath, ArchiveLadder.class.getName(), "--work"));
    }
}

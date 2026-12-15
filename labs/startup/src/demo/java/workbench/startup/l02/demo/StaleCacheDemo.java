package workbench.startup.l02.demo;

import javax.tools.ToolProvider;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.FileTime;
import java.util.ArrayList;
import java.util.List;
import java.util.jar.JarEntry;
import java.util.jar.JarOutputStream;

/**
 * A new JAR with an old archive. The program prints its version. The demo makes the archive with version ONE, then builds
 * a new JAR and starts it with the old archive. It does this for AppCDS, and on JDK 25 also for the AOT cache.
 */
public class StaleCacheDemo {
    static final FileTime TIME = FileTime.fromMillis(1_767_225_600_000L);      // a build tool can give each file one fixed time

    public static void main(String[] args) throws Exception {
        Path classes = Path.of(StaleCacheDemo.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Path dir = Files.createDirectories(classes.getParent().getParent().getParent().resolve("boot02-stale"));
        System.out.printf("JDK %s%n%-9s %-38s %-22s %s%n", Runtime.version(), "archive", "JAR", "the program prints", "classes from an archive");
        test(dir, "AppCDS", "-XX:ArchiveClassesAtExit=", "-XX:SharedArchiveFile=");
        if (Runtime.version().feature() >= 25) test(dir, "AOT", "-XX:AOTCacheOutput=", "-XX:AOTCache=");
    }

    static void test(Path dir, String kind, String make, String use) throws Exception {
        Path jar = dir.resolve("hello.jar"), archive = dir.resolve("hello." + kind);
        Files.deleteIfExists(archive);
        build(dir, jar, "version ONE");
        run(make + archive, jar);                                               // the training run
        row(kind, "the same JAR", run(use + archive, jar));
        build(dir, jar, "version TWO, with a fix");
        row(kind, "a new JAR, another size", run(use + archive, jar));
        build(dir, jar, "version TWO");
        row(kind, "a new JAR, the same size and time", run(use + archive, jar));
    }

    static void row(String kind, String change, List<String> out) {
        String printed = out.stream().filter(l -> l.startsWith("version")).findFirst().orElse("nothing");
        long archived = out.stream().filter(l -> l.contains(" source: shared objects file")).count();
        System.out.printf("%-9s %-38s %-22s %d%n", kind, change, printed, archived);
    }

    /** Compiles a program of one class that prints the message, and packs it into the JAR with a fixed time. */
    static void build(Path dir, Path jar, String message) throws Exception {
        Path src = dir.resolve("src/stale/Hello.java"), out = dir.resolve("classes");
        Files.createDirectories(src.getParent());
        Files.writeString(src, "package stale;\npublic class Hello {\n    public static void main(String[] a) {\n"
                + "        System.out.println(\"" + message + "\");\n    }\n}\n");
        if (ToolProvider.getSystemJavaCompiler().run(null, null, null, "-d", out.toString(), src.toString()) != 0) throw new IllegalStateException();
        try (OutputStream file = Files.newOutputStream(jar); JarOutputStream j = new JarOutputStream(file)) {
            j.putNextEntry(new JarEntry("stale/Hello.class"));
            j.write(Files.readAllBytes(out.resolve("stale/Hello.class")));
            j.closeEntry();
        }
        Files.setLastModifiedTime(jar, TIME);
    }

    static List<String> run(String flag, Path jar) throws Exception {
        List<String> cmd = new ArrayList<>(List.of(Path.of(System.getProperty("java.home"), "bin", "java").toString(), flag));
        cmd.addAll(List.of("-Xlog:class+load", "-cp", jar.toString(), "stale.Hello"));
        Process p = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        List<String> out = p.inputReader().lines().toList();
        p.waitFor();
        return out;
    }
}

package workbench.memory.l06;

import workbench.memory.Jvm;
import workbench.memory.l04.ServiceLoad;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Two seconds of service load in a child JVM that writes its GC log into rotating files with the time of day.
 * Then it prints which collections are in each file, from the oldest file to the newest.
 */
public class GcLogFileDemo {
    public static void main(String[] args) throws IOException {
        if (args.length > 0) {
            ServiceLoad.run(2, 0.55);
            return;
        }
        Path dir = Files.createDirectories(Path.of("build", "gc-logs"));   // labs/memory/build/gc-logs under Gradle
        for (File old : dir.toFile().listFiles((d, name) -> name.startsWith("gc.log"))) old.delete();
        String logging = "-Xlog:gc*:file=" + dir.resolve("gc.log") + ":time,uptime,level,tags:filecount=3,filesize=40k";
        Jvm.lines(List.of("-XX:+UseG1GC", "-Xmx256m", logging), GcLogFileDemo.class.getName(), "load");

        Pattern id = Pattern.compile("GC\\((\\d+)\\)");
        Comparator<Path> byFirstLine = Comparator.comparing(GcLogFileDemo::firstLine);       // the time of day is at its start
        try (Stream<Path> files = Files.list(dir).filter(f -> f.getFileName().toString().startsWith("gc.log")).sorted(byFirstLine)) {
            for (Path file : files.toList()) {
                List<String> ids = id.matcher(Files.readString(file)).results().map(m -> m.group(1)).toList();
                System.out.printf("%-9s %,7d bytes   GC(%s) to GC(%s)%n", file.getFileName(), Files.size(file), ids.getFirst(), ids.getLast());
            }
        }
        System.out.println("the files are in " + dir.toAbsolutePath());
        System.out.println(Files.readAllLines(dir.resolve("gc.log")).stream().filter(l -> l.contains("[gc ") && l.endsWith("ms")).findFirst().orElse(""));
    }

    static String firstLine(Path file) {
        try (Stream<String> lines = Files.lines(file)) {
            return lines.findFirst().orElse("");
        } catch (IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }
}

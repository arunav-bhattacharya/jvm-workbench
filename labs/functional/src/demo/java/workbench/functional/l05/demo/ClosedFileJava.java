package workbench.functional.l05.demo;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.stream.Stream;

/** A stream can leave the block that closes its file. Then the first read is too late. */
public class ClosedFileJava {
    static Stream<String> linesOf(Path file) throws IOException {
        try (Stream<String> lines = Files.lines(file)) {
            return lines.map(String::toUpperCase);   // the file closes here, and no line was read
        }
    }

    public static void main(String[] args) throws IOException {
        Path file = Files.createTempFile("recipes", ".txt");
        Files.writeString(file, "pancakes\nwaffles\n");
        try {
            System.out.println("after the block: " + linesOf(file).toList());
        } catch (RuntimeException e) {
            System.out.println("after the block: " + e);
        }

        // Do the work inside the block, while the file is open.
        try (Stream<String> lines = Files.lines(file)) {
            System.out.println("in the block:    " + lines.map(String::toUpperCase).toList());
        }
        Files.delete(file);
    }
}

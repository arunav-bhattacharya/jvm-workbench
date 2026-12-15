package workbench.bytecode.l01;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** A static initializer reads a file that is not there. Then the file comes, and the class still does not work. */
public class ScriptFileDemo {
    static final Path FILE = Path.of(System.getProperty("java.io.tmpdir"), "hamlet.txt");

    static class Script {
        static final String TEXT = load(FILE);   // runs in <clinit>

        static String load(Path p) {
            if (!Files.exists(p)) throw new IllegalStateException("script file missing: " + p.getFileName());
            return "To be, or not to be";
        }
    }

    static void read(int n) {
        try {
            System.out.println(n + ": " + Script.TEXT);
        } catch (Throwable t) {
            System.out.println(n + ": " + t);
            System.out.println("   cause: " + t.getCause());
        }
    }

    public static void main(String[] args) throws IOException {
        Files.deleteIfExists(FILE);
        read(1);
        read(2);
        Files.writeString(FILE, "To be, or not to be");
        System.out.println("the file is there now: " + Files.exists(FILE));
        read(3);
        Files.delete(FILE);
    }
}

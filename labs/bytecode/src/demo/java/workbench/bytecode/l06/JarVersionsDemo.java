package workbench.bytecode.l06;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import java.util.jar.JarOutputStream;

/** Finds the classes of a jar that are too new for a Java version. The jar is a small test jar that the demo writes. */
public class JarVersionsDemo {
    public static void main(String[] args) throws IOException {
        Path jar = writeTestJar();
        System.out.println("for Java 21:");
        report(jar, 21);
        System.out.println("for Java 17:");
        report(jar, 17);
        Files.delete(jar);
    }

    static void report(Path path, int java) throws IOException {
        try (JarFile jar = new JarFile(path.toFile())) {
            for (JarEntry e : jar.stream().toList()) {
                if (!e.getName().endsWith(".class") || e.getName().startsWith("META-INF/versions/")) continue;
                try (DataInputStream in = new DataInputStream(jar.getInputStream(e))) {
                    in.readInt();                           // magic
                    in.readUnsignedShort();                 // minor
                    int version = in.readUnsignedShort() - 44;
                    if (version > java) System.out.println("  " + e.getName() + " needs Java " + version);
                }
            }
        }
    }

    /** Three copies of one class file, with the major version changed, and one copy for JDK 25 only. */
    static Path writeTestJar() throws IOException {
        byte[] bytes;
        try (InputStream in = JarVersionsDemo.class.getResourceAsStream("FadeStep.class")) { bytes = in.readAllBytes(); }
        Path jar = Files.createTempFile("tickets", ".jar");
        try (JarOutputStream out = new JarOutputStream(Files.newOutputStream(jar))) {
            add(out, "theatre/Seat.class", bytes, 52);
            add(out, "theatre/Desk.class", bytes, 65);
            add(out, "theatre/SeatMap.class", bytes, 69);
            add(out, "META-INF/versions/25/theatre/Seat.class", bytes, 69);
        }
        return jar;
    }

    private static void add(JarOutputStream out, String name, byte[] bytes, int major) throws IOException {
        out.putNextEntry(new JarEntry(name));
        bytes[7] = (byte) major;                            // the low byte of the major version
        out.write(bytes);
        out.closeEntry();
    }
}

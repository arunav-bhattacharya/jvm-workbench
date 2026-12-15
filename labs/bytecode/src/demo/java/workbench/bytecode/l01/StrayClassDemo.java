package workbench.bytecode.l01;

import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;

/** A folder has a false java/lang/String.class and a false theatre/Crown.class. Who reads the two files? */
public class StrayClassDemo {
    public static void main(String[] args) throws Exception {
        Path folder = Files.createTempDirectory("stray");
        for (String file : new String[] {"java/lang/String.class", "theatre/Crown.class"}) {
            Path p = folder.resolve(file);
            Files.createDirectories(p.getParent());
            Files.writeString(p, "this is not a class file");
        }

        try (URLClassLoader loader = new URLClassLoader("folder", new URL[] {folder.toUri().toURL()}, StrayClassDemo.class.getClassLoader())) {
            Class<?> s = loader.loadClass("java.lang.String");       // a parent has it, so the false file stays closed
            System.out.println("java.lang.String: " + (s == String.class ? "the String of the JDK" : "the false file"));
            try {
                loader.loadClass("theatre.Crown");                    // no parent has it, so this loader reads its file
            } catch (ClassFormatError e) {
                System.out.println("theatre.Crown: " + e.getMessage());
            }
        }

        // A loader that does not ask its parent first also cannot replace a class of the JDK.
        try {
            new ClassLoader() {
                Class<?> define(byte[] b) { return defineClass("java.lang.String", b, 0, b.length); }
            }.define(new byte[0]);
        } catch (SecurityException e) {
            System.out.println("defineClass(java.lang.String): " + e.getMessage());
        }
    }
}

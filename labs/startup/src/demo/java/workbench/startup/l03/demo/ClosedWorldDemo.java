package workbench.startup.l03.demo;

import java.io.OutputStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.jar.JarEntry;
import java.util.jar.JarOutputStream;
import java.util.spi.ToolProvider;

/**
 * A model of a closed world, with a normal JVM. It starts at main and follows each class name in the class files, with the
 * tool jdeps. Only these classes go into a new JAR. Then it runs the JAR, and gives it the name of an event class.
 */
public class ClosedWorldDemo {
    static final String WORLD = "workbench.startup.l03.demo.world.", EVENT = WORLD + "ParcelScanned";

    public static void main(String[] args) throws Exception {
        Path classes = Path.of(ClosedWorldDemo.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        build(classes, "no list", List.of());
        build(classes, "a list with ParcelScanned", List.of(EVENT));
    }

    static void build(Path classes, String title, List<String> list) throws Exception {
        Set<String> inside = reachable(classes, WORLD + "DepotProgram");
        inside.addAll(list);
        Path jar = Files.createDirectories(classes.getParent().getParent().getParent().resolve("boot03")).resolve("closed.jar");
        try (OutputStream file = Files.newOutputStream(jar); JarOutputStream j = new JarOutputStream(file)) {
            for (String name : inside) {
                String entry = name.replace('.', '/') + ".class";
                j.putNextEntry(new JarEntry(entry));
                j.write(Files.readAllBytes(classes.resolve(entry)));
                j.closeEntry();
            }
        }
        System.out.println("== " + title + " ==");
        System.out.println("in the JAR: " + inside.stream().map(n -> n.substring(WORLD.length())).toList());
        Process p = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                "-cp", jar.toString(), WORLD + "DepotProgram", EVENT).redirectErrorStream(true).start();
        p.inputReader().lines().filter(l -> !l.startsWith("\tat ")).forEach(l -> System.out.println("  " + l));
        System.out.println("  exit " + p.waitFor());
    }

    /** All classes of the program that a class file names, from `main` on. */
    static Set<String> reachable(Path classes, String main) {
        StringWriter out = new StringWriter();
        ToolProvider.findFirst("jdeps").orElseThrow().run(new PrintWriter(out), new PrintWriter(System.err),
                "-verbose:class", "-filter:none", classes.resolve(WORLD.replace('.', '/')).toString());
        List<String[]> arrows = out.toString().lines().skip(1).map(l -> l.trim().split("\\s+")).toList();   // from -> to
        Set<String> seen = new TreeSet<>(Set.of(main));
        ArrayDeque<String> todo = new ArrayDeque<>(seen);
        while (!todo.isEmpty()) {
            String from = todo.remove();
            for (String[] a : arrows) if (a[0].equals(from) && a[2].startsWith(WORLD) && seen.add(a[2])) todo.add(a[2]);
        }
        return seen;
    }
}

package workbench.container.l01.demo;

import java.io.File;
import java.lang.reflect.Constructor;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;

/** A container that keeps its parts with computeIfAbsent. It wires the same five classes again and again: does it work? */
public class MapGraphDemo {
    public static class SeatingPlan {}
    public static class SalesBook {}
    public static class PriceList { public PriceList(SeatingPlan plan) {} }
    public static class SeatFinder { public SeatFinder(SeatingPlan plan) {} }
    public static class BoxOffice { public BoxOffice(PriceList prices, SeatFinder finder, SalesBook book) {} }

    static final Map<Class<?>, Object> MADE = new ConcurrentHashMap<>();

    static Object build(Class<?> type) {
        return MADE.computeIfAbsent(type, t -> {
            Constructor<?> c = t.getConstructors()[0];
            Object[] args = Arrays.stream(c.getParameterTypes()).map(MapGraphDemo::build).toArray();   // changes MADE again
            try {
                return c.newInstance(args);
            } catch (ReflectiveOperationException e) {
                throw new IllegalArgumentException(e);
            }
        });
    }

    /** Wires the box office one time, and says how it ended. */
    public static String wire() {
        try {
            build(BoxOffice.class);
            return "built " + MADE.size() + " parts";
        } catch (IllegalStateException e) {
            return e.toString();
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) {                                        // a child JVM: one start, one result
            System.out.println(wire());
            return;
        }
        for (String flag : List.of("-Xshare:auto", "-Xshare:off")) {
            for (int start = 1; start <= 3; start++) System.out.printf("java %-13s start %d: %s%n", flag, start, child(flag));
        }

        // a new class loader gives five new classes, so five new hash codes, and an empty map
        URL[] classPath = Arrays.stream(System.getProperty("java.class.path").split(File.pathSeparator))
                .map(MapGraphDemo::url).toArray(URL[]::new);
        Map<String, Integer> results = new TreeMap<>();
        for (int copy = 0; copy < 1_000; copy++) {
            try (URLClassLoader loader = new URLClassLoader(classPath, ClassLoader.getPlatformClassLoader())) {
                Object result = loader.loadClass(MapGraphDemo.class.getName()).getMethod("wire").invoke(null);
                results.merge((String) result, 1, Integer::sum);
            }
        }
        System.out.println("1,000 fresh copies of the classes: " + results);
    }

    static String child(String flag) throws Exception {
        Process p = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(), flag,
                "-cp", System.getProperty("java.class.path"), MapGraphDemo.class.getName(), "once").start();
        String line = p.inputReader().readLine();
        p.waitFor();
        return line;
    }

    static URL url(String entry) {
        try {
            return Path.of(entry).toUri().toURL();
        } catch (java.net.MalformedURLException e) {
            throw new IllegalArgumentException(e);
        }
    }
}

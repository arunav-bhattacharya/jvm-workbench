package workbench.injector.l01.demo;

import java.io.IOException;
import java.lang.reflect.InvocationTargetException;
import java.net.URI;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;

// The same question for javac: does the order of the fields in the plan matter?
//   ./gradlew :injector:demo -Pmain=workbench.injector.l01.demo.OrderDemoJava
public class OrderDemoJava {

    private static final String CREW = """
            class Route {}
            class Driver { final Route route; Driver(Route route) { this.route = route; } }
            """;

    public static void main(String[] args) throws Exception {
        Map<String, String> plans = new LinkedHashMap<>();
        plans.put("the route first", """
                public class Plan {
                    private final Route route = new Route();
                    private final Driver driver = new Driver(route);
                    public String check() { return "the driver has a route: " + (driver.route != null); }
                }
                """);
        plans.put("the driver first", """
                public class Plan {
                    private final Driver driver = new Driver(route);
                    private final Route route = new Route();
                    public String check() { return "the driver has a route: " + (driver.route != null); }
                }
                """);
        plans.put("the driver first, and a method reads the route", """
                public class Plan {
                    private final Driver driver = new Driver(askForRoute());
                    private final Route route = new Route();
                    private Route askForRoute() { return route; }
                    public String check() { return "the driver has a route: " + (driver.route != null); }
                }
                """);
        for (var plan : plans.entrySet()) {
            System.out.println("--- " + plan.getKey());
            compileAndRun(CREW + plan.getValue());
        }
    }

    private static void compileAndRun(String text) throws IOException, ReflectiveOperationException {
        Path classes = Files.createDirectories(Path.of("build/javac-demo/order"));
        JavaFileObject source = new SimpleJavaFileObject(URI.create("string:///Plan.java"), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) {
                return text;
            }
        };
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        DiagnosticCollector<JavaFileObject> diagnostics = new DiagnosticCollector<>();
        boolean ok = javac.getTask(null, null, diagnostics, List.of("-d", classes.toString()), null, List.of(source)).call();
        System.out.println("javac succeeded: " + ok);
        for (Diagnostic<? extends JavaFileObject> d : diagnostics.getDiagnostics()) {
            System.out.println("  Plan.java:" + d.getLineNumber() + ": " + d.getMessage(null));
        }
        if (!ok) return;
        try (URLClassLoader loader = new URLClassLoader(new URL[] {classes.toUri().toURL()})) {
            Class<?> type = loader.loadClass("Plan");
            System.out.println("  " + type.getMethod("check").invoke(type.getConstructor().newInstance()));
        } catch (InvocationTargetException e) {
            System.out.println("  " + e.getCause());
        }
    }
}

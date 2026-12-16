package workbench.ksp.l09.demo;

import java.io.IOException;
import java.io.Writer;
import java.net.URI;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;

// The javac twin of RepackDemo.kt: a processor writes Lamp again, and then a new class next to Lamp.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l09.demo.RepackDemoJava --offline
public class RepackDemoJava {
    static final String LAMP = """
            package movemate;
            @workbench.ksp.annotations.Inventory
            public record Lamp(String name, int bulbs, String shade) {}
            """;
    static final String REPACK = """
            package movemate;
            public record Lamp(String name, int bulbs, String shade) {
                public String inventoryCard() { return "Lamp: name=" + name + ", bulbs=" + bulbs + ", shade=" + shade; }
            }
            """;
    static final String CARDS = """
            package movemate;
            public final class LampCards {
                public static String inventoryCard(Lamp lamp) {
                    return "Lamp: name=" + lamp.name() + ", bulbs=" + lamp.bulbs() + ", shade=" + lamp.shade();
                }
            }
            """;

    /** Writes `text` as the class movemate.`name`, one time. */
    @SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
    static class OneFile extends AbstractProcessor {
        private final String name, text;

        OneFile(String name, String text) { this.name = name; this.text = text; }

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            if (annotations.isEmpty()) return false;
            try (Writer out = processingEnv.getFiler().createSourceFile("movemate." + name).openWriter()) {
                out.write(text);
            } catch (IOException e) {
                System.out.println("  " + e);
            }
            return false;
        }

        @Override
        public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }
    }

    static Path compile(String label, String name, String text) throws IOException {
        Path out = Files.createTempDirectory("repack");
        var lamp = new SimpleJavaFileObject(URI.create("string:///movemate/Lamp.java"), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) { return LAMP; }
        };
        System.out.println("=== " + label);
        var log = new DiagnosticCollector<JavaFileObject>();
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, log, List.of("-d", out.toString()), null, List.of(lamp));
        task.setProcessors(List.of(new OneFile(name, text)));
        System.out.println("  compiled: " + task.call());
        log.getDiagnostics().forEach(d -> System.out.println("  " + d.getKind() + ": " + d.getMessage(null)));
        return out;
    }

    public static void main(String[] args) throws Exception {
        compile("write Lamp again", "Lamp", REPACK);
        Path out = compile("write a new class next to it", "LampCards", CARDS);
        try (var loader = new URLClassLoader(new URL[] {out.toUri().toURL()}, RepackDemoJava.class.getClassLoader())) {
            Class<?> lamp = loader.loadClass("movemate.Lamp");
            Object desk = lamp.getConstructor(String.class, int.class, String.class).newInstance("desk lamp", 1, null);
            System.out.println("  " + loader.loadClass("movemate.LampCards").getMethod("inventoryCard", lamp).invoke(null, desk));
        }
    }
}

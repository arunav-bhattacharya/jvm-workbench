package workbench.ksp.l07.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.annotation.processing.SupportedOptions;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Element;
import javax.lang.model.element.TypeElement;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;
import workbench.ksp.annotations.Inventory;

// Lesson 7, the javac twin of MasterListDemo.kt: one list of all @Inventory classes, with a name from an option (-A).
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l07.demo.MasterListDemoJava --offline
public class MasterListDemoJava {

    @SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
    @SupportedOptions({"movemate.listName", "movemate.listPackage"})
    static class MasterList extends AbstractProcessor {
        private boolean written = false;

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            if (written || roundEnv.processingOver()) return false;
            String listName = processingEnv.getOptions().get("movemate.listName");                    // null when missing
            String pkg = processingEnv.getOptions().getOrDefault("movemate.listPackage", "movemate");  // a default
            if (listName == null) {
                processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR,
                        "MasterList needs the processor option movemate.listName. Add -Amovemate.listName=MovingDayList.");
                return false;
            }
            List<Element> classes = new ArrayList<>(roundEnv.getElementsAnnotatedWith(Inventory.class));
            String names = classes.stream().map(c -> "\"" + c.getSimpleName() + "\"").sorted().collect(Collectors.joining(", "));
            // every class is an originating element; Gradle reads "aggregating" from a file in the jar of the processor
            try (Writer out = processingEnv.getFiler()
                    .createSourceFile(pkg + "." + listName, classes.toArray(new Element[0])).openWriter()) {
                out.write("package " + pkg + ";\npublic class " + listName + " {\n    public static final java.util.List<String> NAMES = java.util.List.of("
                        + names + ");\n}\n");
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
            written = true;
            return false;
        }

        @Override
        public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }
    }

    static void compile(String... options) throws IOException {
        Path dir = Files.createTempDirectory("list");
        var things = new SimpleJavaFileObject(URI.create("string:///movemate/Things.java"), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) {
                return """
                        package movemate;
                        import workbench.ksp.annotations.Inventory;
                        @Inventory record Lamp(String name, int bulbs, String shade) {}
                        @Inventory record Plant(String kind, double potLitres) {}
                        """;
            }
        };
        List<String> args = new ArrayList<>(List.of("-d", dir.toString()));
        args.addAll(List.of(options));
        var log = new DiagnosticCollector<JavaFileObject>();
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, log, args, null, List.of(things));
        task.setProcessors(List.of(new MasterList()));
        System.out.println("compiled: " + task.call());
        log.getDiagnostics().forEach(d -> System.out.println(d.getKind() + ": " + d.getMessage(null)));
        Path list = dir.resolve("movemate/MovingDayList.java");
        if (Files.exists(list)) System.out.print(Files.readString(list));
    }

    public static void main(String[] args) throws IOException {
        System.out.println("=== with -Amovemate.listName=MovingDayList, and one wrong key");
        compile("-Amovemate.listName=MovingDayList", "-Amovemate.listNmae=PackingList");
        System.out.println("=== with no options at all");
        compile();
    }
}

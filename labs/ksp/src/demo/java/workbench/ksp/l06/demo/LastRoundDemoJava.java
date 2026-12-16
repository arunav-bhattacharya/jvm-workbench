package workbench.ksp.l06.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.nio.file.Files;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.ToolProvider;
import workbench.ksp.annotations.Inventory;

// Lesson 6, the javac twin of LastRoundDemo.kt: a file that a processor writes in the last round of javac. It is compiled,
// and no round reads it. javac gives a warning about it, and KSP does not.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l06.demo.LastRoundDemoJava --offline
public class LastRoundDemoJava {

    @SupportedAnnotationTypes("*")
    static class Late extends AbstractProcessor {
        private int round = 0;

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            round++;
            System.out.println("round " + round + ": @Inventory on " + roundEnv.getElementsAnnotatedWith(Inventory.class)
                    + ", processingOver=" + roundEnv.processingOver());
            if (roundEnv.processingOver()) {
                try (Writer out = processingEnv.getFiler().createSourceFile("movemate.Late").openWriter()) {
                    out.write("package movemate;\n@workbench.ksp.annotations.Inventory\npublic record Late(String name) {}\n");
                } catch (IOException e) {
                    throw new UncheckedIOException(e);
                }
            }
            return false;
        }

        @Override
        public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }
    }

    public static void main(String[] args) throws IOException {
        var dir = Files.createTempDirectory("late");
        var log = new DiagnosticCollector<JavaFileObject>();
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, log, List.of("-d", dir.toString()), null,
                List.of(RoundsDemoJava.source("Lamp", "package movemate;\npublic record Lamp(String name) {}\n")));
        task.setProcessors(List.of(new Late()));
        System.out.println("compiled: " + task.call());
        System.out.println(log.getDiagnostics().stream().map(d -> d.getKind() + ": " + d.getMessage(null)).collect(Collectors.joining("\n")));
        System.out.println("Late is compiled: " + Files.exists(dir.resolve("movemate/Late.class")));
    }
}

package workbench.ksp.l06.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.net.URI;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Element;
import javax.lang.model.element.RecordComponentElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.type.TypeKind;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;
import workbench.ksp.annotations.Moving;

// Lesson 6, the javac twin of RoundsDemo.kt: the same receipts, with the annotation processing of javac. javac has
// rounds too, but it does not give a class back. So the processor keeps the names, and looks them up again.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l06.demo.RoundsDemoJava --offline
public class RoundsDemoJava {

    @SupportedAnnotationTypes("*")
    static class Receipts extends AbstractProcessor {
        private final Set<String> waiting = new LinkedHashSet<>();
        private int round = 0;

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            round++;
            List<TypeElement> candidates = new ArrayList<>();
            for (Element e : roundEnv.getElementsAnnotatedWith(Moving.class)) candidates.add((TypeElement) e);
            for (String name : waiting) candidates.add(processingEnv.getElementUtils().getTypeElement(name));
            waiting.clear();
            List<String> written = new ArrayList<>();
            for (TypeElement type : candidates) {
                boolean ready = type.getRecordComponents().stream().noneMatch(c -> c.asType().getKind() == TypeKind.ERROR);
                if (ready) written.add(writeReceipt(type));
                else waiting.add(type.getQualifiedName().toString());
            }
            System.out.println("[receipts] round " + round + ": wrote " + written + ", waiting " + waiting
                    + ", processingOver=" + roundEnv.processingOver());
            if (roundEnv.processingOver()) {
                for (String name : waiting) {
                    processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR,
                            name + "Receipt was never written", processingEnv.getElementUtils().getTypeElement(name));
                }
            }
            return false;
        }

        private String writeReceipt(TypeElement type) {
            String name = type.getSimpleName() + "Receipt";
            String parts = type.getRecordComponents().stream().map(c -> typeName(c) + " " + c.getSimpleName() + ", ")
                    .collect(Collectors.joining());
            try (Writer out = processingEnv.getFiler().createSourceFile("movemate." + name, type).openWriter()) {
                out.write("package movemate;\npublic record " + name + "(" + parts + "String signedBy) {}\n");
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
            return name;
        }

        private static String typeName(RecordComponentElement c) { return c.asType().toString(); }

        @Override
        public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }
    }

    static JavaFileObject source(String name, String code) {
        return new SimpleJavaFileObject(URI.create("string:///movemate/" + name + ".java"), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) { return code; }
        };
    }

    static void run(String what, JavaFileObject... sources) throws IOException {
        System.out.println("=== " + what);
        var log = new DiagnosticCollector<JavaFileObject>();
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, log,
                List.of("-d", Files.createTempDirectory("receipts").toString()), null, List.of(sources));
        task.setProcessors(List.of(new Receipts()));
        System.out.println("compiled: " + task.call());
        for (var d : log.getDiagnostics()) {
            if (d.getKind() == Diagnostic.Kind.ERROR) {
                String file = d.getSource() == null ? "" : d.getSource().getName().replaceAll(".*/", "") + ":" + d.getLineNumber() + ": ";
                System.out.println("error: " + file + d.getMessage(null).lines().findFirst().orElse(""));
            }
        }
    }

    public static void main(String[] args) throws IOException {
        JavaFileObject lamp = source("Lamp", """
                package movemate;
                @workbench.ksp.annotations.Moving
                public record Lamp(String name, int bulbs, String shade) {}
                """);
        JavaFileObject van = source("Van", """
                package movemate;
                @workbench.ksp.annotations.Moving
                public record Van(String plate, LampReceipt lastLoad) {}
                """);
        JavaFileObject trailer = source("Trailer", """
                package movemate;
                @workbench.ksp.annotations.Moving
                public record Trailer(String plate, PianoReceipt load) {}
                """);
        run("1. Van waits for LampReceipt", lamp, van);
        run("2. Trailer waits for PianoReceipt, which nobody writes", trailer);
    }
}

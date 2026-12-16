package workbench.ksp.l08.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.net.URI;
import java.net.URLClassLoader;
import java.net.URL;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.ElementKind;
import javax.lang.model.element.RecordComponentElement;
import javax.lang.model.element.TypeElement;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;
import workbench.ksp.annotations.Builder;

// Lesson 8, the javac twin of WeakTestsDemo.kt and ErrorLinesDemo.kt. The builder processor must refuse null, but not
// for a component with @Nullable. The planted bug: it does not look for @Nullable. Then the same four checks, with javac only.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l08.demo.WeakTestsDemoJava --offline
public class WeakTestsDemoJava {

    @SupportedAnnotationTypes("workbench.ksp.annotations.Builder")
    static class BuilderProcessor extends AbstractProcessor {
        private final boolean bug;

        BuilderProcessor(boolean bug) { this.bug = bug; }

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            for (var element : roundEnv.getElementsAnnotatedWith(Builder.class)) {
                if (element.getKind() != ElementKind.RECORD) {
                    processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR,
                            "@Builder goes on a record, but " + element.getSimpleName() + " is not one", element);
                    continue;
                }
                write((TypeElement) element);
            }
            return false;
        }

        private void write(TypeElement type) {
            String builder = type.getSimpleName() + "Builder";
            StringBuilder text = new StringBuilder("package movemate;\npublic class " + builder + " {\n");
            for (RecordComponentElement c : type.getRecordComponents()) {
                boolean nullable = !bug && c.getAnnotationMirrors().stream().anyMatch(a -> a.toString().endsWith("Nullable"));
                String name = c.getSimpleName().toString(), javaType = c.getAccessor().getReturnType().toString();
                String check = nullable || c.asType().getKind().isPrimitive() ? name : "java.util.Objects.requireNonNull(" + name + ")";
                text.append("  private ").append(javaType).append(" ").append(name).append(";\n");
                text.append("  public ").append(builder).append(" ").append(name).append("(").append(javaType).append(" ").append(name)
                        .append(") { this.").append(name).append(" = ").append(check).append("; return this; }\n");
            }
            String args = type.getRecordComponents().stream().map(c -> c.getSimpleName().toString()).collect(Collectors.joining(", "));
            text.append("  public ").append(type.getSimpleName()).append(" build() { return new ").append(type.getSimpleName())
                    .append("(").append(args).append("); }\n}\n");
            try (Writer out = processingEnv.getFiler().createSourceFile("movemate." + builder, type).openWriter()) {
                out.write(text.toString());
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        }

        @Override
        public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }
    }

    record Run(boolean ok, List<Diagnostic<? extends JavaFileObject>> messages, Path dir) {}

    static Run compile(String fileName, String source, boolean bug) throws IOException {
        Path dir = Files.createTempDirectory("bench");
        var file = new SimpleJavaFileObject(URI.create("string:///movemate/" + fileName), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) { return source; }
        };
        var log = new DiagnosticCollector<JavaFileObject>();
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, log, List.of("-d", dir.toString()), null, List.of(file));
        task.setProcessors(List.of(new BuilderProcessor(bug)));
        return new Run(task.call(), log.getDiagnostics(), dir);
    }

    static final String LAMP = """
            package movemate;

            import workbench.ksp.annotations.Builder;

            @interface Nullable {}

            @Builder
            public record Lamp(String name, int bulbs, @Nullable String shade) {}
            """;

    public static void main(String[] args) throws Exception {
        String golden = Files.readString(compile("Lamp.java", LAMP, false).dir.resolve("movemate/LampBuilder.java")); // from the good processor
        Run run = compile("Lamp.java", LAMP, true);
        String text = Files.readString(run.dir.resolve("movemate/LampBuilder.java"));

        System.out.println("check 1, javac gives true:               " + verdict(run.ok));
        System.out.println("check 2, the text contains LampBuilder:  " + verdict(text.contains("class LampBuilder")));
        List<String> want = golden.lines().toList(), have = text.lines().toList();
        for (int i = 0; i < want.size(); i++) {
            if (!want.get(i).equals(have.get(i))) {
                System.out.println("check 3, the golden text:                FAILS at line " + (i + 1));
                System.out.println("    expected:" + want.get(i).substring(1));
                System.out.println("    actual:  " + have.get(i).substring(1));
            }
        }
        try (var loader = new URLClassLoader(new URL[] {run.dir.toUri().toURL()}, WeakTestsDemoJava.class.getClassLoader())) {
            Class<?> type = loader.loadClass("movemate.LampBuilder");
            Object builder = type.getConstructor().newInstance();
            try {
                type.getMethod("shade", String.class).invoke(builder, (Object) null);
                System.out.println("check 4, call shade(null):               passes");
            } catch (java.lang.reflect.InvocationTargetException e) {
                System.out.println("check 4, call shade(null):               FAILS with " + e.getCause());
            }
        }

        Run bad = compile("Shape.java", """
                package movemate;

                import workbench.ksp.annotations.Builder;

                @Builder
                interface Shape {}
                """, false);
        System.out.println("=== a type that the processor refuses");
        for (var d : bad.messages) {
            System.out.println(d.getKind() + " Shape.java:" + d.getLineNumber() + " " + d.getMessage(null));
        }
    }

    private static String verdict(boolean ok) { return ok ? "passes" : "FAILS"; }
}

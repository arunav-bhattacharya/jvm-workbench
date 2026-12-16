package workbench.ksp.l04.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of TemplateBuilderDemo.kt: a processor for javac that writes a builder as plain text. A type of javac
// prints its full name, so no import is missing. But int cannot be null, and a nested class needs the outer name.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l04.demo.TemplateBuilderDemoJava
public class TemplateBuilderDemoJava {

    @SupportedAnnotationTypes("workbench.ksp.annotations.Builder")
    static class TemplateBuilder extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            for (TypeElement note : annotations)
                ElementFilter.typesIn(env.getElementsAnnotatedWith(note)).forEach(this::writeBuilder);
            return false;
        }

        private void writeBuilder(TypeElement type) {
            String name = type.getSimpleName().toString();
            String pkg = processingEnv.getElementUtils().getPackageOf(type).getQualifiedName().toString();
            try (Writer out = processingEnv.getFiler().createSourceFile(pkg + "." + name + "Builder", type).openWriter()) {
                out.write("package " + pkg + ";\n\nclass " + name + "Builder {\n");
                for (var c : type.getRecordComponents())
                    out.write("    private " + c.asType() + " " + c.getSimpleName() + " = null;\n");
                // the setters have the same form as in the Kotlin demo
                out.write("    " + name + " build() { return new " + name + "("
                        + String.join(", ", type.getRecordComponents().stream().map(c -> c.getSimpleName().toString()).toList()) + "); }\n}\n");
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        }
    }

    public static void main(String[] args) throws IOException {
        Map<String, String> cases = new LinkedHashMap<>();
        cases.put("a type from another package", "import java.time.LocalDate;\n\n@Builder\nrecord Load(LocalDate day) {}\n");
        cases.put("a number", "@Builder\nrecord Lamp(String name, int bulbs) {}\n");
        cases.put("a nested class", "class Kitchen {\n    @Builder\n    record Drawer(String label) {}\n}\n");
        cases.put("a component named in", "@Builder\nrecord Crate(String in) {}\n");
        for (var entry : cases.entrySet()) {
            String source = "package movemate;\n\nimport workbench.ksp.annotations.Builder;\n" + entry.getValue();
            JavacInMemory run = new JavacInMemory("movemate/Case.java", source, new TemplateBuilder());
            System.out.println("=== " + entry.getKey() + ": success=" + run.success);
            run.printGenerated();
            run.messages.forEach(System.out::println);
        }
    }
}

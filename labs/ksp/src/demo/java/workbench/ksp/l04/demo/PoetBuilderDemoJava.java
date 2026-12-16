package workbench.ksp.l04.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.RecordComponentElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.type.PrimitiveType;
import javax.lang.model.type.TypeMirror;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of PoetBuilderDemo.kt. The lab has no library that prints Java, so this processor knows three rules by
// hand: a full name in place of an import, Integer in place of int for a field, and the outer name of a nested class.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l04.demo.PoetBuilderDemoJava
public class PoetBuilderDemoJava {

    static final String MOVE_MATE = """
            package movemate;

            import java.time.LocalDate;
            import workbench.ksp.annotations.Builder;

            @Builder
            record Lamp(String name, int bulbs, String shade) {}

            @Builder
            record Load(LocalDate day) {}

            class Kitchen {
                @Builder
                record Drawer(String label) {}
            }

            class Use {
                public static String everyBuilder() {
                    return new LampBuilder().name("desk lamp").bulbs(1).build() + "\\n"
                        + new LoadBuilder().day(LocalDate.of(2026, 5, 2)).build() + "\\n"
                        + new KitchenDrawerBuilder().label("spoons").build();
                }
            }
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.Builder")
    static class BuilderProcessor extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            for (TypeElement note : annotations)
                ElementFilter.typesIn(env.getElementsAnnotatedWith(note)).forEach(this::writeBuilder);
            return false;
        }

        private void writeBuilder(TypeElement type) {
            String pkg = processingEnv.getElementUtils().getPackageOf(type).getQualifiedName().toString();
            String target = type.getQualifiedName().toString();                            // movemate.Kitchen.Drawer
            String builder = target.substring(pkg.length() + 1).replace(".", "") + "Builder"; // KitchenDrawerBuilder
            List<? extends RecordComponentElement> parts = type.getRecordComponents();
            String fields = parts.stream().map(c -> "    private " + boxed(c.asType()) + " " + c.getSimpleName() + ";\n").collect(Collectors.joining());
            String setters = parts.stream().map(c -> setter(builder, c)).collect(Collectors.joining());
            String names = parts.stream().map(c -> c.getSimpleName().toString()).collect(Collectors.joining(", "));
            String build = "    public " + target + " build() { return new " + target + "(" + names + "); }\n";
            try (Writer out = processingEnv.getFiler().createSourceFile(pkg + "." + builder, type).openWriter()) {
                out.write("package " + pkg + ";\n\npublic class " + builder + " {\n" + fields + setters + build + "}\n");
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        }

        private static String setter(String builder, RecordComponentElement c) {
            String name = c.getSimpleName().toString();
            return "    public " + builder + " " + name + "(" + c.asType() + " " + name + ") {\n"
                    + "        this." + name + " = " + name + ";\n"
                    + "        return this;\n"
                    + "    }\n";
        }

        /** A field starts as null, so int becomes java.lang.Integer. */
        private String boxed(TypeMirror type) {
            return type instanceof PrimitiveType p ? processingEnv.getTypeUtils().boxedClass(p).toString() : type.toString();
        }
    }

    public static void main(String[] args) throws Exception {
        JavacInMemory run = new JavacInMemory("movemate/MoveMate.java", MOVE_MATE, new BuilderProcessor());
        System.out.println("success: " + run.success);
        run.printGenerated();
        run.messages.forEach(System.out::println);
        if (run.success) System.out.println("--- every builder, called:\n" + run.call("movemate.Use", "everyBuilder"));
    }
}

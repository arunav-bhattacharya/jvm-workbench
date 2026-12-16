package workbench.ksp.l03.demo;

import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.lang.model.type.DeclaredType;
import javax.lang.model.type.TypeMirror;
import javax.lang.model.type.WildcardType;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of ShapeDemo.kt: three ways to print a type in a processor for javac. The column typeText has no
// mark for null, because the type system of Java has none.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.ShapeDemoJava
public class ShapeDemoJava {

    static final String CRATE = """
            package movemate;

            import java.util.List;
            import java.util.Map;
            import workbench.ksp.annotations.Label;

            @Label
            record Crate(String shade, List<String> books, Map<String, List<Integer>> sizes, List<?> odds, int weightGrams) {}
            """;

    static String typeText(TypeMirror type) {
        if (type instanceof DeclaredType declared) {
            String name = declared.asElement().getSimpleName().toString();
            List<? extends TypeMirror> arguments = declared.getTypeArguments();
            if (arguments.isEmpty()) return name;
            return name + arguments.stream().map(ShapeDemoJava::typeText).collect(Collectors.joining(", ", "<", ">"));
        }
        if (type instanceof WildcardType) return "?";     // the star of Java
        return type.toString();                              // int and the other primitive types
    }

    @SupportedAnnotationTypes("workbench.ksp.annotations.Label")
    static class ShapeTable extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            for (TypeElement label : annotations) {
                for (TypeElement cls : ElementFilter.typesIn(env.getElementsAnnotatedWith(label))) {
                    for (var c : cls.getRecordComponents()) {
                        TypeMirror type = c.asType();
                        String nameOnly = type instanceof DeclaredType d ? d.asElement().getSimpleName().toString() : type.toString();
                        System.out.printf("%-12s %-60s %-8s %s%n", c.getSimpleName(), type, nameOnly, typeText(type));
                    }
                }
            }
            return false;
        }
    }

    public static void main(String[] args) {
        System.out.printf("%-12s %-60s %-8s %s%n", "component", "toString()", "name", "typeText");
        JavacInMemory run = new JavacInMemory("movemate/Crate.java", CRATE, new ShapeTable());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

package workbench.ksp.l03.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.AnnotationMirror;
import javax.lang.model.element.TypeElement;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of LabelDemo.kt: a processor for javac reads the values of @Handling. javac gives two maps: only the
// written values, and all values with the defaults.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.LabelDemoJava
public class LabelDemoJava {

    static final String ROOMS = """
            package movemate;

            import workbench.ksp.annotations.l03.Care;
            import workbench.ksp.annotations.l03.Handling;

            record Lamp(String name, int bulbs) {}

            @Handling(care = Care.UPRIGHT, packWith = Lamp.class)
            record Bookshelf(int shelves) {}
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.l03.Handling")
    static class HandlingReader extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            for (TypeElement note : annotations) {
                for (var cls : env.getElementsAnnotatedWith(note)) {
                    for (AnnotationMirror mirror : cls.getAnnotationMirrors()) {
                        var written = mirror.getElementValues();
                        var all = processingEnv.getElementUtils().getElementValuesWithDefaults(mirror);
                        all.forEach((argument, value) -> System.out.println(argument.getSimpleName() + " = " + value
                                + (written.containsKey(argument) ? "" : " (default)")
                                + "   as " + kind(value.getValue())));
                    }
                }
            }
            return false;
        }

        private static String kind(Object value) {
            if (value instanceof javax.lang.model.element.VariableElement) return "VariableElement";
            if (value instanceof javax.lang.model.type.TypeMirror) return "TypeMirror";
            return value.getClass().getSimpleName();
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Rooms.java", ROOMS, new HandlingReader());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

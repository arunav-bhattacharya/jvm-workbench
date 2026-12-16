package workbench.ksp.l03.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.lang.model.type.MirroredTypeException;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.annotations.Room;
import workbench.ksp.annotations.l03.Handling;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of FactsDemo.kt: the same calls in a processor for javac.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.FactsDemoJava
public class FactsDemoJava {

    static final String KITCHEN = """
            package movemate;

            import workbench.ksp.annotations.Label;
            import workbench.ksp.annotations.Room;
            import workbench.ksp.annotations.l03.Handling;

            class Place { int floor; }

            @Label @Room(name = "kitchen") @Handling(packWith = Kitchen.Drawer.class)
            class Kitchen extends Place {
                String colour;
                static class Drawer { String label; }
            }
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.Label")
    static class Facts extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            var elements = processingEnv.getElementUtils();
            for (TypeElement note : annotations) {
                for (TypeElement cls : ElementFilter.typesIn(env.getElementsAnnotatedWith(note))) {
                    System.out.println("getEnclosedElements:  " + ElementFilter.fieldsIn(cls.getEnclosedElements()));
                    System.out.println("getAllMembers:        " + ElementFilter.fieldsIn(elements.getAllMembers(cls)));
                    System.out.println("getAnnotation:        " + cls.getAnnotation(Room.class).name());
                    try {
                        cls.getAnnotation(Handling.class).packWith();
                    } catch (MirroredTypeException e) {
                        System.out.println("  with a class:       " + e);
                    }
                }
            }
            if (!env.processingOver()) {
                var object = elements.getTypeElement("java.lang.Object").asType();
                var string = elements.getTypeElement("java.lang.String").asType();
                System.out.println("isAssignable(string, object): " + processingEnv.getTypeUtils().isAssignable(string, object));
            }
            return false;
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Kitchen.java", KITCHEN, new Facts());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

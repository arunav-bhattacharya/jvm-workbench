package workbench.ksp.l02.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Element;
import javax.lang.model.element.TypeElement;
import javax.tools.Diagnostic;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of RungsDemo.kt: a processor for javac that asks for the classes with the note, by the full name
// and by the short name. For the short name, getTypeElement gives null.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l02.demo.RungsDemoJava
public class RungsDemoJava {

    static final String MOVE_MATE = """
            package movemate;

            import workbench.ksp.annotations.Inventory;

            @Inventory
            record Lamp(String name, int bulbs, String shade) {}

            @Inventory
            record Plant(String kind, double potLitres, int waterEveryDays) {}

            record Wardrobe(int doors) {}
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
    static class NoteFinder extends AbstractProcessor {
        private int round = 0;

        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            say("round " + ++round, null);
            for (String name : new String[] {"workbench.ksp.annotations.Inventory", "Inventory"}) {
                TypeElement annotation = processingEnv.getElementUtils().getTypeElement(name);
                if (annotation == null) { say("asked for \"" + name + "\", found no such annotation", null); continue; }
                Set<? extends Element> found = roundEnv.getElementsAnnotatedWith(annotation);
                say("asked for \"" + name + "\", found " + found.size(), null);
                for (Element element : found) say("found " + element.getSimpleName(), element);
            }
            return false;
        }

        private void say(String text, Element where) {
            processingEnv.getMessager().printMessage(Diagnostic.Kind.WARNING, text, where);
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/MoveMate.java", MOVE_MATE, new NoteFinder());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

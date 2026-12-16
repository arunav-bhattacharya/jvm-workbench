package workbench.ksp.l05.demo;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.ElementKind;
import javax.lang.model.element.ExecutableElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.util.ElementFilter;
import javax.tools.Diagnostic;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of ErrorLadderDemo.kt: four processors for javac read the same wrong source. The Messager of javac has
// the same two ideas as the logger of KSP: a kind of message, and the element for the place.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l05.demo.ErrorLadderDemoJava
public class ErrorLadderDemoJava {

    static final String BAD_INPUT = """
            package movemate;

            import workbench.ksp.annotations.Builder;

            @Builder
            interface Wardrobe {}

            @Builder
            enum Size { SMALL, LARGE }
            """;

    abstract static class Rung extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public Set<String> getSupportedAnnotationTypes() { return Set.of("workbench.ksp.annotations.Builder"); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            for (TypeElement note : annotations)
                for (TypeElement type : ElementFilter.typesIn(env.getElementsAnnotatedWith(note)))
                    if (!rung(type) && stopAtFirst()) return false;
            return false;
        }

        abstract boolean rung(TypeElement type);
        boolean stopAtFirst() { return true; }
        void error(String text, TypeElement where) { processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, text, where); }
    }

    /** Rung 1: no check. An interface has no constructor, so getFirst() throws. */
    static class Crashing extends Rung {
        @Override boolean rung(TypeElement type) {
            List<ExecutableElement> constructors = ElementFilter.constructorsIn(type.getEnclosedElements());
            return constructors.getFirst().getParameters() != null;
        }
    }

    /** Rung 2: a check, but the message does not say what or where. */
    static class Vague extends Rung {
        @Override boolean rung(TypeElement type) {
            if (type.getKind() == ElementKind.CLASS) return true;
            error("@Builder cannot build this", null);
            return false;
        }
    }

    /** Rung 3: what is wrong, what to do, and the element for the place. It stops at the first problem. */
    static class Precise extends Rung {
        @Override boolean rung(TypeElement type) {
            if (type.getKind() == ElementKind.CLASS) return true;
            error("@Builder needs a class to build, but " + type.getSimpleName() + " is of the kind " + type.getKind()
                    + ". Put @Builder on a class.", type);
            return false;
        }
    }

    /** Rung 4: the same message, for each wrong type in one build. */
    static class Complete extends Precise {
        @Override boolean stopAtFirst() { return false; }
    }

    public static void main(String[] args) {
        Map<String, Supplier<Rung>> rungs = new LinkedHashMap<>();
        rungs.put("1. no check", Crashing::new);
        rungs.put("2. a check with a vague message", Vague::new);
        rungs.put("3. a precise message on the element", Precise::new);
        rungs.put("4. every problem in one build", Complete::new);
        rungs.forEach((what, rung) -> {
            JavacInMemory run = new JavacInMemory("movemate/Wardrobe.java", BAD_INPUT, rung.get());
            System.out.println("=== " + what + ": success=" + run.success);
            run.messages.forEach(System.out::println);
        });
    }
}

package workbench.ksp.l05.demo;

import java.util.HashSet;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.lang.model.type.TypeKind;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of SetAsideDemo.kt. javac has no validate() and no list of symbols that wait: the processor looks for
// types of the kind ERROR itself, and keeps the names of the classes for the next round.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l05.demo.SetAsideDemoJava
public class SetAsideDemoJava {

    static final String PARCEL = """
            package movemate;

            import workbench.ksp.annotations.Builder;

            @Builder
            record Parcel(String label, Sticker sticker) {}
            """;

    @SupportedAnnotationTypes("*")
    static class Patient extends AbstractProcessor {
        private final Set<String> waiting = new HashSet<>();
        private int round = 0;

        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            round++;
            for (TypeElement type : ElementFilter.typesIn(env.getRootElements()))
                waiting.add(type.getQualifiedName().toString());
            waiting.removeIf(name -> {
                boolean ready = processingEnv.getElementUtils().getTypeElement(name).getRecordComponents().stream()
                        .noneMatch(c -> c.asType().getKind() == TypeKind.ERROR);
                System.out.println("round " + round + ": " + name + (ready ? " is ready" : " must wait"));
                return ready;
            });
            return false;
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Parcel.java", PARCEL, new Patient());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

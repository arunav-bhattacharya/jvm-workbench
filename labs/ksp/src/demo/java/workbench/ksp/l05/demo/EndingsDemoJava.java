package workbench.ksp.l05.demo;

import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Consumer;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.Messager;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import javax.tools.Diagnostic;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of EndingsDemo.kt. javac has no onError() and no finish(): it calls process() one more time, and
// errorRaised() says if there was an error. After an exception, no call comes.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l05.demo.EndingsDemoJava
public class EndingsDemoJava {

    @SupportedAnnotationTypes("*")
    static class Witness extends AbstractProcessor {
        private final Consumer<Messager> act;
        Witness(Consumer<Messager> act) { this.act = act; }

        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            System.out.println("  process: last round=" + env.processingOver() + ", error before=" + env.errorRaised());
            if (!env.processingOver()) act.accept(processingEnv.getMessager());
            return false;
        }
    }

    public static void main(String[] args) {
        Map<String, Consumer<Messager>> ways = new TreeMap<>();
        ways.put("a message of the kind ERROR", m -> m.printMessage(Diagnostic.Kind.ERROR, "wrong class"));
        ways.put("throw", m -> { throw new IllegalStateException("wrong class"); });
        ways.forEach((what, act) -> {
            System.out.println("=== " + what);
            JavacInMemory run = new JavacInMemory("movemate/Lamp.java", "package movemate;\nrecord Lamp(String name) {}\n", new Witness(act));
            run.messages.forEach(line -> System.out.println("  " + line));
        });
    }
}

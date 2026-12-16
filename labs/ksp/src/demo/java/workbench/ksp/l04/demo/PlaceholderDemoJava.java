package workbench.ksp.l04.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of PlaceholderDemo.kt. The lab has no library that prints Java, but the JDK has a tool for three of
// the jobs: getConstantExpression for a text, isKeyword for a name, and the full name of a type.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l04.demo.PlaceholderDemoJava
public class PlaceholderDemoJava {

    @SupportedAnnotationTypes("*")
    static class Printer extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            if (env.processingOver()) return false;
            var elements = processingEnv.getElementUtils();
            System.out.println("a text  " + elements.getConstantExpression("Write $room on each \"fragile\" box"));
            System.out.println("a name  in: keyword=" + SourceVersion.isKeyword("in") + ", class: keyword=" + SourceVersion.isKeyword("class"));
            System.out.println("a type  " + elements.getTypeElement("java.time.LocalDate").asType());
            return false;
        }
    }

    public static void main(String[] args) {
        new JavacInMemory("movemate/Lamp.java", "package movemate;\nrecord Lamp(String name) {}\n", new Printer());
    }
}

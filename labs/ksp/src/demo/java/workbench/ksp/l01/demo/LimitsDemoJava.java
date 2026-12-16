package workbench.ksp.l01.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Element;
import javax.lang.model.element.ExecutableElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.element.VariableElement;
import javax.lang.model.util.ElementFilter;
import workbench.ksp.annotations.Inventory;

// The Java twin of LimitsDemo.kt: a javac annotation processor, from the JDK. It also reads names and types, and
// its API has no method for the code in a method body.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l01.demo.LimitsDemoJava
public class LimitsDemoJava {

    static final String MIRROR = """
            package movemate;

            import workbench.ksp.annotations.Inventory;

            @Inventory
            class Mirror {
                int widthCm;
                int heightCm = 60;
                int areaCm2() { return widthCm * heightCm; }
            }
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
    static class LimitsProcessor extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment round) {
            for (Element mirror : round.getElementsAnnotatedWith(Inventory.class)) {
                System.out.println("class " + mirror.getSimpleName());
                for (VariableElement field : ElementFilter.fieldsIn(mirror.getEnclosedElements()))
                    System.out.println("  field " + field.getSimpleName() + ": " + field.asType());
                for (ExecutableElement method : ElementFilter.methodsIn(mirror.getEnclosedElements()))
                    System.out.println("  method " + method.getSimpleName() + "(): " + method.getReturnType());
            }
            return false;
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Mirror.java", MIRROR, new LimitsProcessor());
        System.out.println("success: " + run.success);
    }
}

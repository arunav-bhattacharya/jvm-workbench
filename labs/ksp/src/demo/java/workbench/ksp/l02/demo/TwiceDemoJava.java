package workbench.ksp.l02.demo;

import java.io.IOException;
import java.io.Writer;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.TypeElement;
import workbench.ksp.l01.demo.JavacInMemory;

// Naive: this will not work. The Java twin of TwiceDemo.kt: a processor that writes the same card in each round.
// javac does not let a processor create one file two times.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l02.demo.TwiceDemoJava
public class TwiceDemoJava {

    static final String LAMP = """
            package movemate;

            import workbench.ksp.annotations.Inventory;

            @Inventory
            record Lamp(String name, int bulbs, String shade) {}
            """;

    @SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
    static class EveryRoundProcessor extends AbstractProcessor {
        private int round = 0;

        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {
            if (roundEnv.processingOver()) return false;
            System.out.println("round " + ++round);
            try (Writer out = processingEnv.getFiler().createSourceFile("movemate.LampInventoryCard").openWriter()) {
                out.write("package movemate;\nclass LampInventoryCard {}\n");
            } catch (IOException e) {           // FilerException is an IOException
                System.out.println(e);
            }
            return false;
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Lamp.java", LAMP, new EveryRoundProcessor());
        System.out.println("success: " + run.success);
    }
}

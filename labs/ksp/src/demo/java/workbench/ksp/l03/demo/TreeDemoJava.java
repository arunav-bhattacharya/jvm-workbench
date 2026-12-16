package workbench.ksp.l03.demo;

import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.ExecutableElement;
import javax.lang.model.element.RecordComponentElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.element.VariableElement;
import javax.lang.model.util.SimpleElementVisitor14;
import workbench.ksp.l01.demo.JavacInMemory;

// The Java twin of TreeDemo.kt: what javac shows a processor about a record and a class. The visitor goes only to
// the children that you send it to. A local variable and an expression are not in the tree.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.TreeDemoJava
public class TreeDemoJava {

    static final String ROOMS = """
            package movemate;

            record Plant(String kind, double potLitres, int waterEveryDays) {}

            class Mirror {
                int widthCm;
                int heightCm;

                int areaCm2() {
                    int area = widthCm * heightCm;
                    return area;
                }
            }
            """;

    @SupportedAnnotationTypes("*")
    static class TreeProcessor extends AbstractProcessor {
        @Override public SourceVersion getSupportedSourceVersion() { return SourceVersion.latestSupported(); }

        @Override public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
            env.getRootElements().forEach(e -> e.accept(new TreePrinter(), ""));
            return false;
        }
    }

    static class TreePrinter extends SimpleElementVisitor14<Void, String> {
        @Override public Void visitType(TypeElement type, String indent) {
            System.out.println(indent + "class " + type.getSimpleName() + "  kind=" + type.getKind() + "  modifiers=" + type.getModifiers());
            type.getEnclosedElements().forEach(child -> child.accept(this, indent + "  "));
            return null;
        }

        @Override public Void visitVariable(VariableElement field, String indent) {
            System.out.println(indent + "field " + field.getSimpleName() + ": " + field.asType());
            return null;
        }

        @Override public Void visitRecordComponent(RecordComponentElement c, String indent) {
            System.out.println(indent + "component " + c.getSimpleName() + ": " + c.asType());
            return null;
        }

        @Override public Void visitExecutable(ExecutableElement method, String indent) {
            System.out.println(indent + "method " + method + ": " + method.getReturnType());
            return null;
        }
    }

    public static void main(String[] args) {
        JavacInMemory run = new JavacInMemory("movemate/Rooms.java", ROOMS, new TreeProcessor());
        System.out.println("success: " + run.success);
        run.messages.forEach(System.out::println);
    }
}

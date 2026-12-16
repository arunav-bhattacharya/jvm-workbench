package workbench.injector.l02.demo;

import java.net.URI;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Element;
import javax.lang.model.element.ExecutableElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.element.VariableElement;
import javax.lang.model.type.TypeMirror;
import javax.lang.model.util.ElementFilter;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;
import workbench.injector.annotations.Component;
import workbench.injector.annotations.Inject;

// The same walk in a javac processor: a set of ready classes, and no path. The driver waits for the truck.
//   ./gradlew :injector:demo -Pmain=workbench.injector.l02.demo.FirstWalkDemoJava
public class FirstWalkDemoJava {

    @SupportedAnnotationTypes("workbench.injector.annotations.Component")
    public static class FirstWalkProcessor extends AbstractProcessor {

        @Override
        public SourceVersion getSupportedSourceVersion() {
            return SourceVersion.latestSupported();
        }

        @Override
        public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment round) {
            for (Element component : round.getElementsAnnotatedWith(Component.class)) {
                for (ExecutableElement entry : ElementFilter.methodsIn(component.getEnclosedElements())) {
                    walk(entry.getReturnType(), new HashSet<>());
                }
            }
            return true;
        }

        private void walk(TypeMirror type, Set<String> done) {
            TypeElement cls = (TypeElement) processingEnv.getTypeUtils().asElement(type);
            if (done.contains(cls.getSimpleName().toString())) return;               // ready: shared
            for (ExecutableElement c : ElementFilter.constructorsIn(cls.getEnclosedElements())) {
                if (c.getAnnotation(Inject.class) == null) continue;
                for (VariableElement p : c.getParameters()) walk(p.asType(), done);
            }
            done.add(cls.getSimpleName().toString());
        }
    }

    public static void main(String[] args) {
        String text = """
                package movemate.cycle;

                import workbench.injector.annotations.*;

                class Driver { @Inject Driver(Truck truck) {} }      // waits for the truck
                class Truck { @Inject Truck(Driver driver) {} }      // which waits for the driver

                @Component interface CyclePlan { Truck truck(); }
                """;
        JavaFileObject source = new SimpleJavaFileObject(URI.create("string:///Cycle.java"), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) {
                return text;
            }
        };
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        JavaCompiler.CompilationTask task = javac.getTask(null, null, null,
                List.of("-classpath", System.getProperty("java.class.path"), "-proc:only"), null, List.of(source));
        task.setProcessors(List.of(new FirstWalkProcessor()));
        try {
            System.out.println("javac succeeded: " + task.call());
        } catch (RuntimeException e) {
            Throwable cause = e.getCause();
            long ours = Arrays.stream(cause.getStackTrace()).filter(f -> f.getMethodName().equals("walk")).count();
            System.out.println("javac stopped: " + cause);
            System.out.println(cause.getStackTrace().length + " stack frames, " + ours + " of them in our walk");
        }
    }
}

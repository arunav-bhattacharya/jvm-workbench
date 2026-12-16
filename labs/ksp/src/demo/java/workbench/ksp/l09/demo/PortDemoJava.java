package workbench.ksp.l09.demo;

import java.net.URI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;
import workbench.ksp.l09.JavacPackingSlipProcessor;

// The javac side of PortDemo.kt: the given javac processor on the Java twins of the four classes. It reads the twins from
// java-twins.txt, and compares the slip with the stored one.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l09.demo.PortDemoJava --offline
public class PortDemoJava {
    static JavaFileObject source(String path, String text) {
        return new SimpleJavaFileObject(URI.create("string:///" + path), JavaFileObject.Kind.SOURCE) {
            @Override
            public CharSequence getCharContent(boolean ignoreEncodingErrors) { return text; }
        };
    }

    public static void main(String[] args) throws Exception {
        Path resources = Path.of("src/test/resources/workbench/ksp/l09");
        List<JavaFileObject> twins = new ArrayList<>();
        for (String part : Files.readString(resources.resolve("java-twins.txt")).split("(?m)^----- ")) {
            String path = part.lines().findFirst().orElse("");
            if (path.endsWith(".java") && !path.endsWith("Shape.java")) twins.add(source(path, part.substring(path.length())));
        }
        Path out = Files.createTempDirectory("slip");
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, null,
                List.of("-d", out.toString(), "-Amovemate.household=Okafor"), null, twins);
        task.setProcessors(List.of(new JavacPackingSlipProcessor()));
        System.out.println("compiled " + twins.size() + " Java classes: " + task.call());

        String slip = Files.readString(out.resolve("META-INF/movemate/packing-slip.txt"));
        System.out.print(slip);
        System.out.println("--- the same as the stored slip: " + slip.equals(Files.readString(resources.resolve("javac-packing-slip.txt"))));
    }
}

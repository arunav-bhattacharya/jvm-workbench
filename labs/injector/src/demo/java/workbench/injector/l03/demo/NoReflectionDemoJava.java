package workbench.injector.l03.demo;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

// The same check in Java: six words, and each file that KSP wrote for the app of lesson 3.
//   ./gradlew :injector:demo -Pmain=workbench.injector.l03.demo.NoReflectionDemoJava
public class NoReflectionDemoJava {

    static final List<String> WORDS =
            List.of("java.lang.reflect", "kotlin.reflect", "::class", "Class.forName", "javaClass", "getDeclared");

    static List<String> found(Path file) throws IOException {
        String text = Files.readString(file);
        return WORDS.stream().filter(text::contains).toList();
    }

    public static void main(String[] args) throws IOException {
        List<Path> files;
        try (var walk = Files.walk(Path.of("app/build/generated/ksp/l03/kotlin"))) {
            files = walk.filter(Files::isRegularFile).sorted().toList();
        }
        for (Path file : files) {
            List<String> words = found(file);
            System.out.println(file.getFileName() + ": " + (words.isEmpty() ? "no reflection" : words));
        }
        System.out.println(files.size() + " files");

        // the same check on a file that does use reflection, to see that the check can fail
        Path container = Path.of("app/src/l03/kotlin/workbench/injector/app/l03/ReflectionContainer.kt");
        System.out.println("ReflectionContainer.kt: " + found(container));
    }
}

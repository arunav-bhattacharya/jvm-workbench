package workbench.ksp.l01.demo;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.net.URI;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import javax.annotation.processing.Processor;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaFileObject;
import javax.tools.SimpleJavaFileObject;
import javax.tools.ToolProvider;

/**
 * Shared by the Java demos of lessons 1 to 5: compiles one Java source text with javac and one annotation processor,
 * as kctfork does for the Kotlin demos. Read the demo first; you do not need this file to follow it.
 */
public class JavacInMemory {

    public final boolean success;
    /** One line for each message of the compiler or the processor: "ERROR Shape.java:6: text". */
    public final List<String> messages = new ArrayList<>();
    private final Path out;

    public JavacInMemory(String fileName, String source, Processor processor) {
        JavaFileObject file = new SimpleJavaFileObject(URI.create("string:///" + fileName), JavaFileObject.Kind.SOURCE) {
            @Override public CharSequence getCharContent(boolean ignoreEncodingErrors) { return source; }
        };
        try {
            out = Files.createTempDirectory("javac-demo");
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        var diagnostics = new DiagnosticCollector<JavaFileObject>();
        List<String> options = List.of("-d", out.toString(), "-classpath", System.getProperty("java.class.path"));
        var task = ToolProvider.getSystemJavaCompiler().getTask(null, null, diagnostics, options, null, List.of(file));
        task.setProcessors(List.of(processor));
        boolean ok;
        try {
            ok = task.call();
        } catch (RuntimeException e) {          // a processor threw an exception
            ok = false;
            messages.add("CRASH " + e.getCause());
        }
        success = ok;
        for (Diagnostic<? extends JavaFileObject> d : diagnostics.getDiagnostics()) {
            String where = d.getSource() == null ? "" : d.getSource().getName().replaceFirst(".*/", "") + ":" + d.getLineNumber() + ": ";
            messages.add(d.getKind() + " " + where + d.getMessage(null));
        }
    }

    /** Prints each source file that the processor wrote. */
    public void printGenerated() throws IOException {
        try (var paths = Files.walk(out)) {
            for (Path p : paths.filter(f -> f.toString().endsWith(".java")).sorted(Comparator.naturalOrder()).toList())
                System.out.print("--- " + out.relativize(p) + "\n" + Files.readString(p));
        }
    }

    /** Calls a static method with no parameters of a class from this compilation. */
    public Object call(String className, String method) throws Exception {
        var loader = new URLClassLoader(new URL[] {out.toUri().toURL()});
        var target = loader.loadClass(className).getMethod(method);
        target.setAccessible(true);            // the class itself need not be public
        return target.invoke(null);
    }
}

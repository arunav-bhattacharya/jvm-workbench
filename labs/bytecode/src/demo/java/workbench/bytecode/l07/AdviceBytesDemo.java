package workbench.bytecode.l07;

import net.bytebuddy.ByteBuddy;
import net.bytebuddy.asm.Advice;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static net.bytebuddy.matcher.ElementMatchers.named;

/** Applies an advice to a small class and writes the new class file, so that javap can show the copied code. */
public class AdviceBytesDemo {
    public static class SoundBoard {
        public String play(String cue) { return cue; }
    }

    public static class Counter {
        public static int calls;
    }

    public static class CountingAdvice {
        @Advice.OnMethodEnter
        static void enter() { Counter.calls++; }
    }

    public static void main(String[] args) throws IOException {
        byte[] bytes = new ByteBuddy()
                .redefine(SoundBoard.class)
                .visit(Advice.to(CountingAdvice.class).on(named("play")))
                .make()
                .getBytes();
        Path file = Path.of("build/advice/SoundBoard.class");          // Gradle runs the demo in labs/bytecode
        Files.createDirectories(file.getParent());
        Files.write(file, bytes);
        System.out.println("wrote " + bytes.length + " bytes to " + file);
    }
}

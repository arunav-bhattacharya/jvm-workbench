package workbench.bytecode.l07

import net.bytebuddy.ByteBuddy
import net.bytebuddy.asm.Advice
import net.bytebuddy.matcher.ElementMatchers.named
import java.nio.file.Files
import java.nio.file.Path

class KAdviceBoard {
    fun play(cue: String): String = cue
}

object KCounter {
    @JvmField var calls = 0
}

object KCountingAdvice {
    @JvmStatic
    @Advice.OnMethodEnter
    fun enter() { KCounter.calls++ }
}

/** Applies an advice to a small class and writes the new class file, so that javap can show the copied code. */
fun main() {
    val bytes = ByteBuddy()
        .redefine(KAdviceBoard::class.java)
        .visit(Advice.to(KCountingAdvice::class.java).on(named("play")))
        .make()
        .bytes
    val file = Path.of("build/advice/KAdviceBoard.class")          // Gradle runs the demo in labs/bytecode
    Files.createDirectories(file.parent)
    Files.write(file, bytes)
    println("wrote ${bytes.size} bytes to $file")
}

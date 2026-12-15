package workbench.bytecode.l01

import java.nio.file.Files
import java.nio.file.Path

private val FILE: Path = Path.of(System.getProperty("java.io.tmpdir"), "hamlet.txt")

object KScript {
    val TEXT: String = load(FILE)               // runs in <clinit>

    fun load(p: Path): String {
        check(Files.exists(p)) { "script file missing: ${p.fileName}" }
        return "To be, or not to be"
    }
}

private fun read(n: Int) {
    try {
        println("$n: ${KScript.TEXT}")
    } catch (t: Throwable) {
        println("$n: $t")
        println("   cause: ${t.cause}")
    }
}

/** A static initializer reads a file that is not there. Then the file comes, and the class still does not work. */
fun main() {
    Files.deleteIfExists(FILE)
    read(1)
    read(2)
    Files.writeString(FILE, "To be, or not to be")
    println("the file is there now: ${Files.exists(FILE)}")
    read(3)
    Files.delete(FILE)
}

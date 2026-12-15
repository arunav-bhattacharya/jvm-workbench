package workbench.bytecode.l01

import java.net.URLClassLoader
import java.nio.file.Files

/** A folder has a false java/lang/String.class and a false theatre/Crown.class. Who reads the two files? */
fun main() {
    val folder = Files.createTempDirectory("stray")
    for (file in listOf("java/lang/String.class", "theatre/Crown.class")) {
        val p = folder.resolve(file)
        Files.createDirectories(p.parent)
        Files.writeString(p, "this is not a class file")
    }

    URLClassLoader("folder", arrayOf(folder.toUri().toURL()), KForge::class.java.classLoader).use { loader ->
        val s = loader.loadClass("java.lang.String")           // a parent has it, so the false file stays closed
        println("java.lang.String: " + if (s == String::class.java) "the String of the JDK" else "the false file")
        try {
            loader.loadClass("theatre.Crown")                   // no parent has it, so this loader reads its file
        } catch (e: ClassFormatError) {
            println("theatre.Crown: ${e.message}")
        }
    }

    // A loader that does not ask its parent first also cannot replace a class of the JDK.
    try {
        KForge().define(ByteArray(0))
    } catch (e: SecurityException) {
        println("defineClass(java.lang.String): ${e.message}")
    }
}

private class KForge : ClassLoader() {
    fun define(b: ByteArray): Class<*> = defineClass("java.lang.String", b, 0, b.size)
}

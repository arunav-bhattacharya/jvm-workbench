package workbench.bytecode.l06

import java.io.DataInputStream
import java.nio.file.Files
import java.nio.file.Path
import java.util.jar.JarEntry
import java.util.jar.JarFile
import java.util.jar.JarOutputStream

/** Finds the classes of a jar that are too new for a Java version. The jar is a small test jar that the demo writes. */
fun main() {
    val jar = writeTestJar()
    println("for Java 21:")
    report(jar, 21)
    println("for Java 17:")
    report(jar, 17)
    Files.delete(jar)
}

private fun report(path: Path, java: Int) = JarFile(path.toFile()).use { jar ->
    for (e in jar.stream()) {
        if (!e.name.endsWith(".class") || e.name.startsWith("META-INF/versions/")) continue
        DataInputStream(jar.getInputStream(e)).use { input ->
            input.readInt()                                 // magic
            input.readUnsignedShort()                       // minor
            val version = input.readUnsignedShort() - 44
            if (version > java) println("  ${e.name} needs Java $version")
        }
    }
}

/** Three copies of one class file, with the major version changed, and one copy for JDK 25 only. */
private fun writeTestJar(): Path {
    val bytes = FadeStep::class.java.getResourceAsStream("FadeStep.class")!!.use { it.readAllBytes() }
    val jar = Files.createTempFile("tickets", ".jar")
    JarOutputStream(Files.newOutputStream(jar)).use { out ->
        fun add(name: String, major: Int) {
            out.putNextEntry(JarEntry(name))
            bytes[7] = major.toByte()                       // the low byte of the major version
            out.write(bytes)
            out.closeEntry()
        }
        add("theatre/Seat.class", 52)
        add("theatre/Desk.class", 65)
        add("theatre/SeatMap.class", 69)
        add("META-INF/versions/25/theatre/Seat.class", 69)
    }
    return jar
}

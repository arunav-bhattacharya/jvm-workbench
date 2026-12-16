package workbench.performance.l04

import java.nio.file.Files
import java.nio.file.Path

// Kotlin twin of ContendedDemo.java: it starts the same small class (the text SOURCE of ContendedDemo) in a new JVM,
// with and without the flag. The layout comes from the JVM, so the language of the class changes nothing.

fun main() {
    val file = Files.createTempDirectory("contended").resolve("Counters.java")
    Files.writeString(file, ContendedDemo.SOURCE)
    val java = Path.of(System.getProperty("java.home"), "bin", "java").toString()
    for (flag in listOf(null, "-XX:-RestrictContended")) {
        println(if (flag == null) "with no flag" else "with $flag")
        val command = listOfNotNull(java, "-Djol.skipHotspotSAAttach=true", "--add-exports", ContendedDemo.EXPORT,
            "-cp", System.getProperty("java.class.path"), flag, file.toString())
        val p = ProcessBuilder(command).redirectErrorStream(true).start()
        p.inputReader().useLines { lines -> lines.filter { it.startsWith("  ") }.forEach(::println) }   // no warnings
        p.waitFor()
    }
}

package workbench.startup.l03.demo

import java.io.File
import java.io.PrintWriter
import java.io.StringWriter
import java.nio.file.Files
import java.nio.file.Path
import java.util.jar.JarEntry
import java.util.jar.JarOutputStream
import java.util.spi.ToolProvider

private object ClosedAnchor
private const val WORLD = "workbench.startup.l03.demo.worldkt."
private const val EVENT = WORLD + "ParcelScanned"

/**
 * A model of a closed world, with a normal JVM. It starts at main and follows each class name in the class files, with the
 * tool jdeps. Only these classes go into a new JAR. Then it runs the JAR, and gives it the name of an event class.
 */
fun main() {
    val classes = Path.of(ClosedAnchor::class.java.protectionDomain.codeSource.location.toURI())
    build(classes, "no list", emptyList())
    build(classes, "a list with ParcelScanned", listOf(EVENT))
}

private fun build(classes: Path, title: String, list: List<String>) {
    val inside = (reachable(classes, WORLD + "DepotProgramKt") + list).sorted()
    val jar = Files.createDirectories(classes.parent.parent.parent.resolve("boot03")).resolve("closed-kt.jar")
    JarOutputStream(Files.newOutputStream(jar)).use { j ->
        for (name in inside) {
            val entry = name.replace('.', '/') + ".class"
            j.putNextEntry(JarEntry(entry))
            j.write(Files.readAllBytes(classes.resolve(entry)))
            j.closeEntry()
        }
    }
    println("== $title ==")
    println("in the JAR: ${inside.map { it.removePrefix(WORLD) }}")
    val stdlib = Path.of(KotlinVersion::class.java.protectionDomain.codeSource.location.toURI())
    val p = ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
        "-cp", "$jar${File.pathSeparator}$stdlib", WORLD + "DepotProgramKt", EVENT).redirectErrorStream(true).start()
    p.inputReader().readLines().filterNot { it.startsWith("\tat ") }.forEach { println("  $it") }
    println("  exit ${p.waitFor()}")
}

/** All classes of the program that a class file names, from `main` on. */
private fun reachable(classes: Path, main: String): Set<String> {
    val out = StringWriter()
    ToolProvider.findFirst("jdeps").orElseThrow().run(PrintWriter(out), PrintWriter(System.err),
        "-verbose:class", "-filter:none", classes.resolve(WORLD.replace('.', '/')).toString())
    val arrows = out.toString().lines().drop(1).map { it.trim().split(Regex("\\s+")) }.filter { it.size >= 3 }   // from -> to
    val seen = sortedSetOf(main)
    val todo = ArrayDeque(seen)
    while (todo.isNotEmpty()) {
        val from = todo.removeFirst()
        for (a in arrows) if (a[0] == from && a[2].startsWith(WORLD) && seen.add(a[2])) todo.add(a[2])
    }
    return seen
}

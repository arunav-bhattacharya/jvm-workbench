package workbench.startup.l02.demo

import java.nio.file.Files
import java.nio.file.Path
import java.nio.file.attribute.FileTime
import java.util.jar.JarEntry
import java.util.jar.JarOutputStream
import javax.tools.ToolProvider
import kotlin.io.path.deleteIfExists
import kotlin.io.path.writeText

private object StaleAnchor
private val TIME = FileTime.fromMillis(1_767_225_600_000L)                     // a build tool can give each file one fixed time

/**
 * A new JAR with an old archive. The program prints its version. The demo makes the archive with version ONE, then builds
 * a new JAR and starts it with the old archive. It does this for AppCDS, and on JDK 25 also for the AOT cache.
 */
fun main() {
    val classes = Path.of(StaleAnchor::class.java.protectionDomain.codeSource.location.toURI())
    val dir = Files.createDirectories(classes.parent.parent.parent.resolve("boot02-stale-kt"))
    println("JDK ${Runtime.version()}")
    println("%-9s %-38s %-22s %s".format("archive", "JAR", "the program prints", "classes from an archive"))
    test(dir, "AppCDS", "-XX:ArchiveClassesAtExit=", "-XX:SharedArchiveFile=")
    if (Runtime.version().feature() >= 25) test(dir, "AOT", "-XX:AOTCacheOutput=", "-XX:AOTCache=")
}

private fun test(dir: Path, kind: String, make: String, use: String) {
    val jar = dir.resolve("hello.jar")
    val archive = dir.resolve("hello.$kind")
    archive.deleteIfExists()
    build(dir, jar, "version ONE")
    run(make + archive, jar)                                                   // the training run
    row(kind, "the same JAR", run(use + archive, jar))
    build(dir, jar, "version TWO, with a fix")
    row(kind, "a new JAR, another size", run(use + archive, jar))
    build(dir, jar, "version TWO")
    row(kind, "a new JAR, the same size and time", run(use + archive, jar))
}

private fun row(kind: String, change: String, out: List<String>) {
    val printed = out.firstOrNull { it.startsWith("version") } ?: "nothing"
    val archived = out.count { " source: shared objects file" in it }
    println("%-9s %-38s %-22s %d".format(kind, change, printed, archived))
}

/** Compiles a program of one class that prints the message, and packs it into the JAR with a fixed time. */
private fun build(dir: Path, jar: Path, message: String) {
    val src = dir.resolve("src/stale/Hello.java")
    val out = dir.resolve("classes")
    Files.createDirectories(src.parent)
    src.writeText("package stale;\npublic class Hello {\n    public static void main(String[] a) {\n" +
        "        System.out.println(\"$message\");\n    }\n}\n")
    check(ToolProvider.getSystemJavaCompiler().run(null, null, null, "-d", out.toString(), src.toString()) == 0)
    JarOutputStream(Files.newOutputStream(jar)).use { j ->
        j.putNextEntry(JarEntry("stale/Hello.class"))
        j.write(Files.readAllBytes(out.resolve("stale/Hello.class")))
        j.closeEntry()
    }
    Files.setLastModifiedTime(jar, TIME)
}

private fun run(flag: String, jar: Path): List<String> {
    val java = Path.of(System.getProperty("java.home"), "bin", "java").toString()
    val p = ProcessBuilder(java, flag, "-Xlog:class+load", "-cp", jar.toString(), "stale.Hello").redirectErrorStream(true).start()
    return p.inputReader().readLines().also { p.waitFor() }
}

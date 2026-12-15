package workbench.startup.l02.demo

import java.io.File
import java.nio.file.Files
import java.nio.file.Path
import java.nio.file.StandardCopyOption

/**
 * One AOT cache, and ten starts. Nine of them are a little different from the training run (JDK 25 or later).
 * For each start, the table shows how many classes came from the cache. The last two lines use a second cache,
 * from a training run with ZGC.
 */
fun main() {
    val jar = serviceJar()
    val aot = jar.resolveSibling("fit-kt.aot")
    val zgc = jar.resolveSibling("fit-zgc-kt.aot")
    val moved = Files.createDirectories(jar.resolveSibling("moved")).resolve("service-kt.jar")
    Files.copy(jar, moved, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.COPY_ATTRIBUTES)
    val other = Files.copy(jar, jar.resolveSibling("other-kt.jar"), StandardCopyOption.REPLACE_EXISTING)
    runWork(listOf("-XX:AOTCacheOutput=$aot"), withStdlib(jar))
    runWork(listOf("-XX:AOTCacheOutput=$zgc", "-XX:+UseZGC"), withStdlib(jar))

    println("JDK ${Runtime.version()}")
    println("%-38s %14s".format("the start", "from the cache"))
    fun row(change: String, cache: Path, classPath: String, vararg flags: String) {
        val cached = runWork(flags.toList() + listOf("-XX:AOTCache=$cache", "-Xlog:class+load"), classPath).count { " source: shared objects file" in it }
        println("%-38s %14d".format(change, cached))
    }
    row("the same as in training", aot, withStdlib(jar))
    row("-XX:+UseSerialGC", aot, withStdlib(jar), "-XX:+UseSerialGC")
    row("-XX:+UseZGC", aot, withStdlib(jar), "-XX:+UseZGC")
    row("-Xmx40g", aot, withStdlib(jar), "-Xmx40g")
    row("one more JAR at the end", aot, withStdlib(jar) + File.pathSeparator + other)
    row("one more JAR at the front", aot, "$other${File.pathSeparator}${withStdlib(jar)}")
    row("the JAR in another folder", aot, withStdlib(moved))
    row("--add-modules jdk.compiler", aot, withStdlib(jar), "--add-modules", "jdk.compiler")
    row("a debugger", aot, withStdlib(jar), "-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=0")
    row("a wrong file name", jar.resolveSibling("nope.aot"), withStdlib(jar))
    row("trained and started with ZGC", zgc, withStdlib(jar), "-XX:+UseZGC")
    row("trained with ZGC, started without", zgc, withStdlib(jar))
}

private fun runWork(flags: List<String>, classPath: String): List<String> =
    run(flags, listOf("-cp", classPath, "workbench.startup.l02.demo.ArchiveLadderKt", "--work"))

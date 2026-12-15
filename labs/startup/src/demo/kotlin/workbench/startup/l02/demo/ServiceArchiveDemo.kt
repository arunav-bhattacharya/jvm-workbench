package workbench.startup.l02.demo

import workbench.startup.l01.demo.STARTS
import workbench.startup.l01.demo.TIMER
import workbench.startup.l01.demo.answers
import workbench.startup.l01.demo.freePort
import workbench.startup.l01.demo.javaCommand
import workbench.startup.l01.demo.start
import workbench.startup.l01.demo.trackRequest
import workbench.startup.l01.demo.warmUpClient
import java.io.File
import java.nio.file.Files
import java.nio.file.Path

private object ServiceAnchor

/**
 * Starts the parcel service from a JAR with four setups, 15 times each and in turns: no archive, the archive of the JDK,
 * an AppCDS archive, and an AOT cache (JDK 25). The clock is outside: from the launch to the first 200.
 */
fun main() {
    val jar = serviceJar()
    val jsa = jar.resolveSibling("service-kt.jsa")
    val aot = jar.resolveSibling("service-kt.aot")
    warmUpClient()
    val setups = linkedMapOf("no archive (-Xshare:off)" to listOf("-Xshare:off"), "archive of the JDK" to emptyList())
    train(jar, "-XX:ArchiveClassesAtExit=$jsa", requests = 2)
    setups["AppCDS archive"] = listOf("-XX:SharedArchiveFile=$jsa")
    if (Runtime.version().feature() >= 25) {
        train(jar, "-XX:AOTCacheOutput=$aot", requests = 2)
        setups["AOT cache"] = listOf("-XX:AOTCache=$aot")
    }
    measure(jar, setups)
}

/** Starts each setup 15 times, in turns, and prints the lowest, the middle and the highest time in ms. */
fun measure(jar: Path, setups: Map<String, List<String>>) {
    val rounds = List(STARTS + 1) { setups.mapValues { (_, flags) -> start(TIMER, flags, withStdlib(jar)) } }.drop(1)   // the first round is not counted
    println("JDK ${Runtime.version()}, $STARTS starts each, in ms")
    println("%-28s %22s %16s".format("", "launch to first 200", "first request"))
    for (name in setups.keys) {
        val first = rounds.map { it.getValue(name).first200 }.sorted()
        val alone = rounds.map { it.getValue(name).firstRequest }.sorted()
        println("%-28s %6.0f %7.0f %7.0f %16.1f".format(name, first.first(), first[STARTS / 2], first.last(), alone[STARTS / 2]))
    }
}

/** The training run: start the service with the flag, send some requests, and stop it. The JVM writes the file at its exit. */
fun train(jar: Path, flag: String, requests: Int) {
    val port = freePort()
    val service = ProcessBuilder(javaCommand, flag, "-cp", withStdlib(jar), TIMER, "--serve", "$port").redirectErrorStream(true).start()
    val lines = service.inputReader()
    generateSequence { lines.readLine() }.first { "started in" in it }
    repeat(requests) { answers(trackRequest(port)) }
    service.toHandle().destroy()                                     // SIGTERM, as a server gets it
    lines.forEachLine { }
    service.waitFor()
}

fun serviceJar(): Path {
    val classes = Path.of(ServiceAnchor::class.java.protectionDomain.codeSource.location.toURI())
    val dir = Files.createDirectories(classes.parent.parent.parent.resolve("boot02"))
    return packJar(classes, dir.resolve("service-kt.jar"))
}

fun withStdlib(jar: Path): String =
    jar.toString() + File.pathSeparator + Path.of(KotlinVersion::class.java.protectionDomain.codeSource.location.toURI())

package workbench.startup.l03.demo

import java.io.File
import java.io.ObjectInputStream
import java.io.ObjectOutputStream
import java.nio.file.Files
import java.nio.file.Path
import java.time.Instant
import java.util.Random

/** An object of Kotlin has its static code in its own class, so a build could run this code too. */
private object InstanceInfo {
    val startedAt: Instant = Instant.now()
    val jitter = Random()                                   // a random wait before a retry
}

/**
 * Static state, made at each start or made one time in a build. A JVM runs the static code at each start. A native image
 * can run it in the build, and store the objects in the binary. This demo is a model of that with a normal JVM: one
 * process runs the static code and writes the objects into a file, and each later start only reads the file.
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        println("the static code runs at each start:")
        repeat(2) { launch("start") }
        println("the static code runs one time, in the build:")
        launch("build")
        repeat(2) { launch("start-image") }
        return
    }
    val image = Path.of(args[1])
    when (args[0]) {
        "start" -> print(InstanceInfo.startedAt, InstanceInfo.jitter)
        "build" -> ObjectOutputStream(Files.newOutputStream(image)).use {
            it.writeObject(InstanceInfo.startedAt)
            it.writeObject(InstanceInfo.jitter)
        }
        "start-image" -> ObjectInputStream(Files.newInputStream(image)).use { print(it.readObject() as Instant, it.readObject() as Random) }
    }
}

private fun print(startedAt: Instant, jitter: Random) = println("  started at $startedAt, wait ${jitter.nextInt(250)} ms")

private fun launch(mode: String) {
    val classes = Path.of(InstanceInfo::class.java.protectionDomain.codeSource.location.toURI())
    val stdlib = Path.of(KotlinVersion::class.java.protectionDomain.codeSource.location.toURI())
    val image = Files.createDirectories(classes.parent.parent.parent.resolve("boot03")).resolve("image-kt.bin")
    ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
        "-cp", "$classes${File.pathSeparator}$stdlib", "workbench.startup.l03.demo.BuildTimeInitDemoKt", mode, image.toString()).inheritIO().start().waitFor()
}

package workbench.memory.l06

import workbench.memory.Jvm
import workbench.memory.l04.serviceLoad
import java.nio.file.Path
import kotlin.io.path.createDirectories
import kotlin.io.path.deleteExisting
import kotlin.io.path.fileSize
import kotlin.io.path.listDirectoryEntries
import kotlin.io.path.name
import kotlin.io.path.readLines

/**
 * Two seconds of service load in a child JVM that writes its GC log into rotating files with the time of day.
 * Then it prints which collections are in each file, from the oldest file to the newest.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        serviceLoad(2.0, 0.55)
        return
    }
    val dir = Path.of("build", "gc-logs").createDirectories()              // labs/memory/build/gc-logs under Gradle
    dir.listDirectoryEntries("gc.log*").forEach { it.deleteExisting() }
    val logging = "-Xlog:gc*:file=${dir.resolve("gc.log")}:time,uptime,level,tags:filecount=3,filesize=40k"
    Jvm.lines(listOf("-XX:+UseG1GC", "-Xmx256m", logging), "workbench.memory.l06.GcLogFileDemoKt", "load")

    val id = Regex("""GC\((\d+)\)""")
    val byAge = dir.listDirectoryEntries("gc.log*").sortedBy { it.readLines().first() }   // the time of day is at the start of a line
    for (file in byAge) {
        val ids = file.readLines().mapNotNull { id.find(it)?.groupValues?.get(1) }
        println("%-9s %,7d bytes   GC(%s) to GC(%s)".format(file.name, file.fileSize(), ids.first(), ids.last()))
    }
    println("the files are in ${dir.toAbsolutePath()}")
    println(dir.resolve("gc.log").readLines().firstOrNull { "[gc " in it && it.endsWith("ms") } ?: "")
}

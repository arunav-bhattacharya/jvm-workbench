package workbench.startup.l01.demo

import java.nio.file.Path

/**
 * Starts the service with four sets of flags, sends one request, and then reads its memory in three ways:
 * the objects in the heap, the memory that the JVM asked for (committed), and the pages that are in RAM (RSS).
 */
fun main() {
    warmUpClient()
    println("JDK ${Runtime.version()}, in MB:")
    println("%-36s %9s %15s %14s %5s".format("flags", "heap used", "heap committed", "all committed", "RSS"))
    footprint()
    footprint("-Xms2g")
    footprint("-Xms2g", "-XX:+AlwaysPreTouch")
    footprint("-Xmx64m", "-XX:+UseSerialGC")
}

private fun footprint(vararg flags: String) {
    val port = freePort()
    val service = ProcessBuilder(listOf(javaCommand, "-XX:NativeMemoryTracking=summary") + flags +
        listOf("-cp", System.getProperty("java.class.path"), TIMER, "--serve", "$port")).redirectErrorStream(true).start()
    while (!answers(trackRequest(port))) Thread.sleep(5)

    val pid = service.pid().toString()
    val rssKb = run("ps", "-o", "rss=", "-p", pid).trim().toLong()   // first: jcmd itself also touches pages
    val jcmd = Path.of(System.getProperty("java.home"), "bin", "jcmd").toString()
    val heap = run(jcmd, pid, "GC.heap_info")
    val nmt = run(jcmd, pid, "VM.native_memory", "summary")
    fun kb(regex: String) = Regex(regex).find(nmt)?.groupValues?.get(1)?.toLong() ?: -1
    val usedKb = Regex(", used (\\d+)K").findAll(heap).sumOf { it.groupValues[1].toLong() }
    println("%-36s %9d %15d %14d %5d".format(flags.joinToString(" "), usedKb / 1024,
        kb("Java Heap \\(reserved=\\d+KB, committed=(\\d+)KB") / 1024, kb("Total: reserved=\\d+KB, committed=(\\d+)KB") / 1024, rssKb / 1024))
    service.destroy()
    service.waitFor()
}

private fun run(vararg cmd: String): String =
    ProcessBuilder(*cmd).redirectErrorStream(true).start().inputStream.readAllBytes().decodeToString()

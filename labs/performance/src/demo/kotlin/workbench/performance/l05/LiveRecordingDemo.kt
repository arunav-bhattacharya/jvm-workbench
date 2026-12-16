package workbench.performance.l05

import java.nio.file.Path

// Kotlin twin of LiveRecordingDemo.java: the report service runs with no flag for JFR. jcmd starts a recording in the running
// JVM, copies the data to a file, and stops the recording.

private fun jcmd(pid: Long, vararg command: String) {
    println("$ jcmd $pid ${command.joinToString(" ")}")
    val tool = Path.of(System.getProperty("java.home"), "bin", "jcmd").toString()
    val p = ProcessBuilder(tool, "$pid", *command).redirectErrorStream(true).start()
    p.inputReader().readLines().filter { it.isNotBlank() && it != "$pid:" }.forEach { println("  $it") }
    p.waitFor()
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return kRunWorkload(60)
    val java = ProcessHandle.current().info().command().orElse("java")
    val service = ProcessBuilder(java, "-cp", System.getProperty("java.class.path"),
        "workbench.performance.l05.LiveRecordingDemoKt", "child").inheritIO().start()
    try {
        Thread.sleep(1_500)                                           // the service runs, and nobody records
        val file = Path.of("build", "live-kt.jfr").toAbsolutePath()
        jcmd(service.pid(), "JFR.start", "name=reports", "settings=profile")
        Thread.sleep(2_000)
        jcmd(service.pid(), "JFR.check")
        jcmd(service.pid(), "JFR.dump", "name=reports", "filename=$file")
        println("  is the service still alive? ${service.isAlive}")
        jcmd(service.pid(), "JFR.stop", "name=reports")
    } finally {
        service.destroy()
    }
}

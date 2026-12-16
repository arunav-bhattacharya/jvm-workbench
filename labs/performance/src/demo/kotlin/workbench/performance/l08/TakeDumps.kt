package workbench.performance.l08

import java.nio.file.Files
import java.nio.file.Path

// Kotlin twin of TakeDumps.java: it starts FrozenServiceKt in a second JVM, takes three thread dumps with jcmd, 5 seconds
// apart, and one dump with the virtual threads. Then it stops the service. The files are in build/ and end with -kt.txt.

private fun jcmd(pid: Long, vararg command: String): String {
    val tool = Path.of(System.getProperty("java.home"), "bin", "jcmd").toString()
    val p = ProcessBuilder(tool, "$pid", *command).redirectErrorStream(true).start()
    return p.inputReader().readText().also { p.waitFor() }
}

fun main() {
    val java = ProcessHandle.current().info().command().orElse("java")
    val service = ProcessBuilder(java, "-cp", System.getProperty("java.class.path"), "workbench.performance.l08.FrozenServiceKt", "60").start()
    val pid = service.pid()
    try {
        service.inputReader().readLine()                              // the service says that it is ready
        for (i in 1..3) {
            Thread.sleep(if (i == 1) 1_000 else 5_000)
            Files.writeString(Path.of("build", "dump-$i-kt.txt"), jcmd(pid, "Thread.print", "-l"))
            println("jcmd $pid Thread.print -l > build/dump-$i-kt.txt")
        }
        jcmd(pid, "Thread.dump_to_file", "-overwrite", Path.of("build", "threads-kt.txt").toAbsolutePath().toString())
        println("jcmd $pid Thread.dump_to_file -overwrite build/threads-kt.txt")
    } finally {
        service.destroy()
    }
}

package workbench.concurrency.l02

import java.nio.file.Path
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread

private val logbook = Any()
private val lock = ReentrantLock()

// Takes a thread dump of this program with jcmd, and prints the first lines of three threads.
// Argument: seconds to stay alive after the dump, so that you can run jcmd by hand (0 by default).
fun main(args: Array<String>) {
    val stay = args.firstOrNull()?.toInt() ?: 0
    val pid = ProcessHandle.current().pid()
    lock.lock()                                                  // main holds the ReentrantLock...
    synchronized(logbook) {                                      // ...and the lock of the logbook
        thread(name = "relay-asleep", isDaemon = true) {
            try { Thread.sleep(60_000) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
        }
        thread(name = "relay-at-synchronized", isDaemon = true) { synchronized(logbook) { } }
        thread(name = "relay-at-reentrantlock", isDaemon = true) { lock.lock(); lock.unlock() }
        Thread.sleep(300)                                        // each thread gets to its place

        val jcmd = Path.of(System.getProperty("java.home"), "bin", "jcmd").toString()
        val dump = ProcessBuilder(jcmd, pid.toString(), "Thread.print").redirectErrorStream(true).start()
        dump.inputReader().useLines { lines ->
            var left = 0
            for (raw in lines) {
                var line = raw
                if (line.startsWith("\"relay-")) {               // the first line of an entry
                    left = 4
                    line = line.substring(0, line.indexOf('"', 1) + 1) + " ..."
                }
                if (left-- > 0) println(line)
            }
        }
        if (stay > 0) {
            println("pid $pid: for the next $stay seconds, run: jcmd $pid Thread.print")
            Thread.sleep(stay * 1000L)
        }
    }
    lock.unlock()
}

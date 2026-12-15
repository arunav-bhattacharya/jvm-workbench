package workbench.concurrency.l10

import java.lang.management.ManagementFactory
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Semaphore
import kotlin.concurrent.thread

// Two threads each hold one permit of a Semaphore of 2, and each thread waits for a second permit.
// No thread can go on. The demo asks the deadlock detector of the JVM, and prints the states.
// With -Pargs=30 the demo stays alive for 30 seconds, so that you can run jcmd <pid> Thread.print.
fun main(args: Array<String>) {
    val bank = Semaphore(2)
    val bothHold = CountDownLatch(2)
    val calls = List(2) { i ->
        thread(isDaemon = true, name = "call-$i") {
            try {
                bank.acquire()                                         // the first permit
                bothHold.countDown()
                bothHold.await()                                       // now each thread holds one permit
                bank.acquire()                                         // the second permit: no permit is left
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
            }
        }
    }
    Thread.sleep(500)
    for (t in calls) {
        val where = t.stackTrace.lastOrNull { it.className.endsWith(".Semaphore") }?.let { "Semaphore.${it.methodName}()" } ?: ""
        println("${t.name}: ${t.state} in $where")
    }
    println("permits: ${bank.availablePermits()}, threads in the queue: ${bank.queueLength}")
    val found = ManagementFactory.getThreadMXBean().findDeadlockedThreads()
    println("findDeadlockedThreads(): " + if (found == null) "null (no deadlock found)" else "${found.size} threads")
    if (args.isNotEmpty()) {
        println("pid ${ProcessHandle.current().pid()}, alive for ${args[0]} s")
        Thread.sleep(args[0].toLong() * 1_000)
    }
}

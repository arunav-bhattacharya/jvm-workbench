package workbench.performance.l08

import java.util.concurrent.CountDownLatch

// Kotlin twin of DeadlockDemo.java: two threads merge two chapters, and each one locks its own chapter first.
// Then the JVM takes a thread dump of itself.

private val chapter1 = Any()
private val chapter2 = Any()
private val bothHaveOne = CountDownLatch(2)

private fun merge(first: Any, second: Any) {
    synchronized(first) {
        bothHaveOne.countDown()
        bothHaveOne.await()
        synchronized(second) { println("merged") }                    // nobody gets here
    }
}

fun main() {
    Thread.ofPlatform().daemon().name("merge-A").start { merge(chapter1, chapter2) }
    Thread.ofPlatform().daemon().name("merge-B").start { merge(chapter2, chapter1) }
    bothHaveOne.await()
    Thread.sleep(200)
    val dump = TakeDumps.jcmd(ProcessHandle.current().pid(), "Thread.print")   // the helper of the Java demo
    val start = dump.indexOf("Found one Java-level deadlock")
    println(if (start < 0) "no deadlock in the dump" else dump.substring(start))
}

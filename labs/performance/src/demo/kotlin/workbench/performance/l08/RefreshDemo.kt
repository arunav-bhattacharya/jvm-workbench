package workbench.performance.l08

import java.util.concurrent.atomic.AtomicInteger

// Kotlin twin of RefreshDemo.java: how many reports do four workers write while one refresh waits 1 second for the document store?

private val catalog = Any()

private fun askStore() = Thread.sleep(1_000)                          // the slow call

private fun refreshWithLock() = synchronized(catalog) { askStore() }  // all reports wait for the store

private fun refreshThenLock() {
    askStore()                                                        // no lock here
    synchronized(catalog) { /* put the new list in */ }
}

private fun reportsDuring(refresh: () -> Unit): Int {
    val written = AtomicInteger()
    val refresher = Thread.ofPlatform().name("catalog-refresh").start { refresh() }
    Thread.sleep(100)                                                 // the refresh waits for the store now
    for (w in 1..4) Thread.ofPlatform().daemon().name("report-worker-$w").start {
        while (refresher.isAlive) {
            synchronized(catalog) { if (refresher.isAlive) written.incrementAndGet() }
            Thread.sleep(10)
        }
    }
    Thread.sleep(800)                                                 // the refresh still waits
    return written.get().also { refresher.join() }
}

fun main() {
    println("store call inside the lock:  ${reportsDuring(::refreshWithLock)} reports")
    println("store call outside the lock: ${reportsDuring(::refreshThenLock)} reports")
}

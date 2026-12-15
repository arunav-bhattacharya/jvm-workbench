package workbench.concurrency.l04

import kotlin.concurrent.thread

// Eight threads count 100,000 card declines each. Three counters differ only in the object that they lock on.
private interface Counter {
    fun recordDecline()
    fun total(): Int
}

// The Java twin has a fourth counter that locks on an Integer field. Kotlin does not compile that counter:
//     private var declines = 0
//     fun recordDecline() { synchronized(declines) { declines++ } }
// stops with "Synchronizing on 'Int' is forbidden."

// Locks on a new object in each call, so no two threads ask for the same lock.
private class FreshLock : Counter {
    private var declines = 0
    override fun recordDecline() { synchronized(Any()) { declines++ } }
    override fun total(): Int = declines
}

// The count is one for all objects (it is in the companion object), but each object locks on itself.
private class LockPerObject : Counter {
    companion object { private var declines = 0 }
    @Synchronized override fun recordDecline() { declines++ }
    @Synchronized override fun total(): Int = declines
}

// One private lock object in a val for the one count.
private class PrivateLock : Counter {
    private val lock = Any()
    private var declines = 0
    override fun recordDecline() { synchronized(lock) { declines++ } }
    override fun total(): Int = synchronized(lock) { declines }
}

fun main() {
    val fresh = FreshLock()
    val good = PrivateLock()
    val perThread = List(8) { LockPerObject() }
    count { fresh }
    report("lock on Any():                  ", fresh)
    count { perThread[it] }
    report("shared count, lock on this:     ", perThread[0])
    count { good }
    report("lock on a private val:          ", good)
}

// Starts eight threads and waits for them. Thread i uses the counter that pick gives for i.
private fun count(pick: (Int) -> Counter) {
    val threads = List(8) { i ->
        val c = pick(i)
        thread { repeat(100_000) { c.recordDecline() } }
    }
    threads.forEach { it.join() }
}

private fun report(label: String, c: Counter) {
    println("%s %,7d of 800,000 declines".format(label, c.total()))
}

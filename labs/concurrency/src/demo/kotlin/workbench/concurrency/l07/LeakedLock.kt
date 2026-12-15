package workbench.concurrency.l07

import java.util.concurrent.TimeUnit
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread
import kotlin.concurrent.withLock

// A thread throws an exception between lock() and unlock(). Try -Pargs=finally.
private val lock = ReentrantLock()
private val entries = mutableListOf<String>()     // guarded by lock

fun main(args: Array<String>) {
    val withFinally = args.firstOrNull() == "finally"
    val first = thread(start = false, name = "teller-1") {
        if (withFinally) postSafe(null) else post(null)        // a bad input: null
    }
    first.setUncaughtExceptionHandler { t, e -> println("${t.name} ended with $e") }
    first.start()
    first.join()
    println("teller-1 is ${first.state}, lock held: ${lock.isLocked}")

    thread(name = "teller-2") {
        if (lock.tryLock(1, TimeUnit.SECONDS)) {               // lock() waits here with no end
            try { println("teller-2 got the lock") } finally { lock.unlock() }
        } else {
            println("teller-2 got no lock in 1 second")
        }
    }.join()
}

private fun post(entry: String?) {
    lock.lock()
    entries.add(entry!!.trim())                // throws for null, and the next line does not run
    lock.unlock()
}

private fun postSafe(entry: String?) {
    lock.withLock {                            // lock(), try, finally unlock()
        entries.add(entry!!.trim())
    }
}

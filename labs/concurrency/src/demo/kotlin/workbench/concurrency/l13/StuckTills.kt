package workbench.concurrency.l13

import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread
import kotlin.concurrent.withLock

// A program to take thread dumps of. till-0 takes a ReentrantLock and makes a slow call with the lock in its hand.
// till-1, till-2 and till-3 wait for that lock. clerk-0 holds a monitor, and clerk-1 waits for it.
// idle-0 is in Object.wait(), and busy-0 counts in a loop. The program prints its PID and stays alive
// for 60 seconds (or for the number of seconds in -Pargs).
private val drawer = ReentrantLock()
private val printer = Any()
private val bell = Object()
@Volatile private var open = true

private fun slowCall(ms: Long) {
    try { Thread.sleep(ms) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
}

fun main(args: Array<String>) {
    val ms = (args.firstOrNull()?.toLong() ?: 60L) * 1_000
    val first = thread(name = "till-0") {
        drawer.withLock { slowCall(ms) }                            // a slow call with the lock in its hand
    }
    Thread.sleep(200)
    for (i in 1..3) thread(name = "till-$i") { drawer.withLock { slowCall(1) } }   // waits for till-0
    thread(name = "clerk-0") { synchronized(printer) { slowCall(ms) } }
    Thread.sleep(200)
    thread(name = "clerk-1") { synchronized(printer) { slowCall(1) } }
    thread(name = "idle-0") {
        synchronized(bell) {
            try { while (open) bell.wait() } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
        }
    }
    thread(name = "busy-0") { var n = 0L; while (open) n++ }

    val pid = ProcessHandle.current().pid()
    println("PID $pid. In a second terminal, run: jcmd $pid Thread.print -l")
    println("The program ends after ${ms / 1_000} seconds.")
    first.join()
    open = false
    synchronized(bell) { bell.notifyAll() }
    println("till-0 gave the lock back.")
}

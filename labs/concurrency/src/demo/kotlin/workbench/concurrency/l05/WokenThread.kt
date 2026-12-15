package workbench.concurrency.l05

import java.util.ArrayDeque
import kotlin.concurrent.thread

// One cook waits for an order. A waiter adds it, calls notifyAll(), and keeps the lock for 500 ms more.
@Suppress("PLATFORM_CLASS_MAPPED_TO_KOTLIN")
private val lock = Object()
private val rail = ArrayDeque<String>()
private val t0 = System.nanoTime()

fun main() {
    val cook = thread(name = "cook") {
        synchronized(lock) {
            while (rail.isEmpty()) lock.wait()              // gives the lock back while it waits
            say("cook took ${rail.removeFirst()}")
        }
    }
    while (cook.state != Thread.State.WAITING) Thread.sleep(10)
    say("cook in wait():          ${cook.state}")

    val waiter = thread(name = "waiter") {
        synchronized(lock) {                                // the cook is in a block on lock, and the waiter gets in
            rail.addLast("order-1")
            lock.notifyAll()
            say("waiter called notifyAll()")
            Thread.sleep(500)                               // the waiter keeps the lock for 500 ms more
            say("waiter leaves the block")
        }
    }
    Thread.sleep(250)                                       // the middle of the 500 ms
    say("cook after notifyAll():  ${cook.state}")
    cook.join()
    waiter.join()
}

private fun say(s: String) {
    println("%4d ms: %s".format((System.nanoTime() - t0) / 1_000_000, s))
}

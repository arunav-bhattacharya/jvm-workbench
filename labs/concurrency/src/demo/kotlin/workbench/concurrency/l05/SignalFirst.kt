package workbench.concurrency.l05

import kotlin.concurrent.thread

// The dish is ready before the waiter starts to wait. With the argument "state", the waiter waits for a field.
@Suppress("PLATFORM_CLASS_MAPPED_TO_KOTLIN")
private val lock = Object()
private var dishReady = false                               // guarded by lock

fun main(args: Array<String>) {
    val useState = args.firstOrNull() == "state"
    synchronized(lock) {                                    // the kitchen: the dish is ready, and no thread waits
        dishReady = true
        lock.notifyAll()
    }
    val t0 = System.nanoTime()
    val waiter = thread(name = "waiter") {
        synchronized(lock) {
            try {
                if (useState) {
                    while (!dishReady) lock.wait()          // waits for a state
                } else {
                    lock.wait()                             // waits for a signal, and the signal came before
                }
            } catch (e: InterruptedException) {
                println("waiter: interrupted in wait()")
                return@thread
            }
            println("waiter: the dish is ready")
        }
    }
    waiter.join(2_000)
    println("after %,d ms the waiter thread is %s".format((System.nanoTime() - t0) / 1_000_000, waiter.state))
    waiter.interrupt()                                      // so that the demo ends
    waiter.join()
}

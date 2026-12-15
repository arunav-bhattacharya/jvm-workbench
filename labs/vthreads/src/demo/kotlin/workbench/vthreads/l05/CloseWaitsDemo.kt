package workbench.vthreads.l05

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/**
 * One task waits, and its finally block needs 150 ms for cleanup. The demo cancels the task in two
 * ways, and then calls close() on the executor. Does close() wait until the cleanup is done?
 * The answer depends on the JDK.
 */
fun main() {
    println("JDK ${Runtime.version()}")
    runCase("future.cancel(true)")
    runCase("shutdownNow()")
}

private fun runCase(how: String) {
    val cleanupDone = AtomicBoolean()
    val started = CountDownLatch(1)
    val perTask = Executors.newVirtualThreadPerTaskExecutor()
    val bank = perTask.submit {
        started.countDown()
        try {
            Thread.sleep(60_000)                         // the bank call: waits until an interrupt
        } catch (e: InterruptedException) {
            // cancelled
        } finally {
            cleanup(150)                                 // for example: give a connection back
            cleanupDone.set(true)
        }
    }
    started.await()

    val t0 = System.nanoTime()
    if (how.startsWith("future")) bank.cancel(true)      // interrupts the thread, and the future is done at once
    else perTask.shutdownNow()                           // interrupts the thread, and leaves the future
    perTask.close()                                      // waits for the tasks of the executor
    println("%-20s close() returned after %3d ms, cleanup done: %s"
        .format(how, (System.nanoTime() - t0) / 1_000_000, cleanupDone.get()))
    Thread.sleep(300)                                    // let a cleanup that still runs end
}

/** Work of about `ms` milliseconds that an interrupt does not stop. */
private fun cleanup(ms: Long) {
    val end = System.nanoTime() + ms * 1_000_000
    while (System.nanoTime() < end) {
        try {
            Thread.sleep(10)
        } catch (e: InterruptedException) {
            // go on with the cleanup
        }
    }
}

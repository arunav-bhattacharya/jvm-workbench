package workbench.executors.l09

import java.util.TreeMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

private fun waitForPrinter(printer: CountDownLatch) {
    try {
        printer.await()                                    // the printer never answers
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()
    }
}

private fun pool(name: String, named: Boolean): ExecutorService {
    val factory = if (named) Thread.ofPlatform().name("$name-", 0).factory()   // grill-0, grill-1, ...
    else Executors.defaultThreadFactory()                                       // pool-N-thread-M
    val pool = Executors.newFixedThreadPool(2, factory)
    pool.execute {}
    pool.execute {}                                        // two tasks, so the two threads exist
    return pool
}

/**
 * Three pools of 2 threads, and one task that hangs. Which pool has the stuck thread?
 * Args: [named] gives each pool a name; [hold] keeps the JVM for 30 s, for jcmd.
 */
fun main(args: Array<String>) {
    val named = args.isNotEmpty() && args[0] != "plain"
    val hold = args.lastOrNull() == "hold"
    val grill = pool("grill", named)
    val fryer = pool("fryer", named)
    val billing = pool("billing", named)
    val printer = CountDownLatch(1)
    billing.execute { waitForPrinter(printer) }            // one thread of the billing pool hangs
    Thread.sleep(200)

    val lines = TreeMap<String, String>()                  // what a thread dump shows: name, state, place
    Thread.getAllStackTraces().forEach { (thread, stack) ->
        for (frame in stack) {
            val idle = frame.methodName == "getTask"
            if (idle || frame.methodName == "waitForPrinter") {
                lines[thread.name] = "%-16s %-8s %s".format(thread.name, thread.state,
                    if (idle) "idle, waits for a task" else "in NamesDemo.waitForPrinter")
                break
            }
        }
    }
    lines.values.forEach(::println)

    if (hold) {
        println("for 30 s, run: jcmd ${ProcessHandle.current().pid()} Thread.print")
        Thread.sleep(30_000)
    }
    printer.countDown()
    grill.shutdown()
    fryer.shutdown()
    billing.shutdown()
}

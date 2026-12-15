package workbench.vthreads.l04

import java.util.concurrent.Callable
import java.util.concurrent.Executors

/**
 * A small request needs the processor for less than 1 ms. It starts while one calculation for each
 * core runs. First the calculations run on virtual threads, then on a pool of platform threads.
 * Each line shows how long the small request waited before its first line ran.
 *
 * Args: the time of one calculation in ms. Default: 1000.
 */
fun main(args: Array<String>) {
    val ms = args.getOrNull(0)?.toLong() ?: 1000
    val cores = Runtime.getRuntime().availableProcessors()
    calculate(50)                                        // warm up the JIT once

    // 1. each calculation on its own virtual thread: the calculations hold all carriers
    Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
        repeat(cores) { perTask.execute { calculate(ms) } }
        Thread.sleep(20)                                 // main is a platform thread
        println("%d calculations on virtual threads:      the small request waited %,5d ms".format(cores, smallRequest()))
    }

    // 2. each virtual thread gives its calculation to a pool of platform threads, and waits in get()
    Executors.newFixedThreadPool(cores).use { cpu ->
        Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
            repeat(cores) {
                perTask.execute { cpu.submit(Callable { calculate(ms) }).get() }   // the virtual thread unmounts here
            }
            Thread.sleep(20)
            println("%d calculations on a platform pool:      the small request waited %,5d ms".format(cores, smallRequest()))
        }
    }
}

/** Starts one virtual thread, and returns the time before its first line ran, in ms. */
private fun smallRequest(): Long {
    val t0 = System.nanoTime()
    var waited = 0L
    Thread.ofVirtual().start { waited = (System.nanoTime() - t0) / 1_000_000 }.join()
    return waited
}

/** Calculates for about `ms` milliseconds, and never blocks. */
private fun calculate(ms: Long): Long {
    val end = System.nanoTime() + ms * 1_000_000
    var x = 1L
    while (System.nanoTime() < end) x = x * 31 + 7
    return x
}

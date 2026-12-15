package workbench.executors.l06

import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executors
import java.util.concurrent.ForkJoinPool

private fun slowCall(): String {
    Thread.sleep(300)                                    // a call to another service
    return Thread.currentThread().name
}

/**
 * Slow calls with no pool fill the common pool, and a small task of another part of the program waits.
 * Pass "io" to give the slow calls their own pool.
 */
fun main(args: Array<String>) {
    val ownPool = args.firstOrNull() == "io"
    val n = ForkJoinPool.getCommonPoolParallelism()
    Executors.newFixedThreadPool(n, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        val slow = List(n) {
            if (ownPool) CompletableFuture.supplyAsync(::slowCall, io) else CompletableFuture.supplyAsync(::slowCall)
        }
        // another part of the program: one small task with no pool
        val asked = System.nanoTime()
        val small = CompletableFuture.supplyAsync { (System.nanoTime() - asked) / 1_000_000 }

        println("threads in the common pool: $n")
        println("$n slow calls of 300 ms, the first on ${slow[0].join()}")
        println("a small task with no pool waited ${small.join()} ms for a thread")
    }
}

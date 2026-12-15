package workbench.nio.l05

import io.vertx.core.Vertx
import io.vertx.core.VertxOptions

/**
 * Blocks an event loop on purpose, and the blocked-thread checker of Vert.x reports it.
 * Arguments: the sleep in ms (default 6000), and the number of tasks that sleep, one after the other (default 1).
 */
fun main(args: Array<String>) {
    val sleepMs = args.getOrNull(0)?.toLong() ?: 6_000L
    val tasks = args.getOrNull(1)?.toInt() ?: 1
    val defaults = VertxOptions()
    println("checker defaults: a check each ${defaults.blockedThreadCheckInterval} ms, a warning above " +
        "${defaults.maxEventLoopExecuteTime / 1_000_000} ms, a stack trace above ${defaults.warningExceptionTime / 1_000_000} ms")
    val vertx = Vertx.vertx(defaults)
    val context = vertx.getOrCreateContext()               // one event-loop context for each task
    val t0 = System.nanoTime()
    for (n in 1..tasks) {
        context.runOnContext {
            if (n == 1) println("[handler] $tasks task(s), Thread.sleep($sleepMs) in each, on ${Thread.currentThread().name}")
            Thread.sleep(sleepMs)                          // in place of a database call, a lock or a slow loop
            if (n == tasks) println("[handler] the event loop was busy for ${(System.nanoTime() - t0) / 1_000_000} ms")
        }
    }
    Thread.sleep(sleepMs * tasks + 300)
    vertx.close().toCompletionStage().toCompletableFuture().get()
}

package workbench.nio.l06

import io.vertx.core.Context
import io.vertx.core.Vertx
import io.vertx.core.VertxOptions
import java.util.concurrent.TimeUnit

/**
 * A plain Vert.x with the settings that Quarkus 3.40.1 gives to its Vert.x (VertxCoreRecorder and VertxConfiguration).
 * Then one task blocks an event loop. No Quarkus runs here. Argument: the sleep in ms (default 5000).
 */
fun main(args: Array<String>) {
    val sleepMs = args.getOrNull(0)?.toLong() ?: 5_000L
    val cpus = Runtime.getRuntime().availableProcessors()
    val maxHeapMb = Runtime.getRuntime().maxMemory() / (1024 * 1024)
    val quarkusLoops = maxOf(2L, minOf(maxHeapMb / 10, cpus.toLong())).toInt()   // VertxCoreRecorder.calculateDefaultIOThreads
    println("event loops: plain Vert.x ${VertxOptions.DEFAULT_EVENT_LOOP_POOL_SIZE}, " +
        "Quarkus rule max(2, min($maxHeapMb MB / 10, $cpus cpus)) = $quarkusLoops")

    val options = VertxOptions()
        .setEventLoopPoolSize(quarkusLoops)
        .setMaxEventLoopExecuteTime(2).setMaxEventLoopExecuteTimeUnit(TimeUnit.SECONDS)   // Quarkus: 2 s, the same as Vert.x
        .setWarningExceptionTime(2).setWarningExceptionTimeUnit(TimeUnit.SECONDS)         // Quarkus: 2 s, Vert.x: 5 s
        .setBlockedThreadCheckInterval(2_000)                                             // Quarkus: the same 2 s, Vert.x: 1 s
    println("checker: a check each ${options.blockedThreadCheckInterval} ms, a warning above " +
        "${options.maxEventLoopExecuteTimeUnit.toMillis(options.maxEventLoopExecuteTime)} ms, a stack trace above " +
        "${options.warningExceptionTimeUnit.toMillis(options.warningExceptionTime)} ms")
    val vertx = Vertx.vertx(options)
    val t0 = System.nanoTime()
    vertx.runOnContext {
        println("[endpoint] Thread.sleep($sleepMs) on ${Thread.currentThread().name}, Context.isOnEventLoopThread()=${Context.isOnEventLoopThread()}")
        Thread.sleep(sleepMs)   // a database call in an endpoint that returns Uni
        println("[endpoint] the IO thread was busy for ${(System.nanoTime() - t0) / 1_000_000} ms")
    }
    Thread.sleep(sleepMs + 300)
    vertx.close().toCompletionStage().toCompletableFuture().get()
}

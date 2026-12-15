package workbench.nio.l06

import io.vertx.core.Context
import io.vertx.core.Future
import io.vertx.core.Promise
import io.vertx.core.Vertx
import java.util.TreeSet
import java.util.concurrent.Callable
import java.util.concurrent.TimeUnit

/**
 * One body, three labels. The body is a blocking lookup of 300 ms, and four requests arrive at the same moment.
 * A plain Vert.x runs the body on the thread that Quarkus REST selects for each signature. No Quarkus runs here.
 * The last two lines put a guard before the lookup, as Quarkus does before a JTA transaction.
 * Argument: the number of requests (default 4).
 */
private fun lookup(guard: Boolean): String {              // a blocking database call
    if (guard && Context.isOnEventLoopThread()) throw IllegalStateException("Attempting a blocking lookup on an IO thread")
    Thread.sleep(300)
    return Thread.currentThread().name
}

/** The request arrives on the IO thread. The body runs there, or on the worker pool. */
private fun invoke(vertx: Vertx, io: Context, onIoThread: Boolean, body: Callable<String>): Future<String> {
    val reply = Promise.promise<String>()
    io.runOnContext {
        if (onIoThread) {
            try {
                reply.complete(body.call())                              // on the event loop
            } catch (e: Exception) {
                reply.fail(e)
            }
        } else {
            vertx.executeBlocking(body, false).onComplete(reply)         // on the worker pool
        }
    }
    return reply.future()
}

private fun <T> Future<T>.await10(): T = toCompletionStage().toCompletableFuture().get(10, TimeUnit.SECONDS)

fun main(args: Array<String>) {
    val requests = args.getOrNull(0)?.toInt() ?: 4
    val vertx = Vertx.vertx()
    val io = vertx.getOrCreateContext()                   // each request arrives on this IO thread
    println("$requests requests at the same moment, and the body of each endpoint is a blocking lookup of 300 ms")
    for (signature in listOf("Price price(...)", "Uni<Price> price(...)", "@Blocking Uni<Price> price(...)")) {
        val onIoThread = signature.startsWith("Uni")                       // the rule: Uni and no annotation
        val t0 = System.nanoTime()
        val replies = List(requests) { invoke(vertx, io, onIoThread) { lookup(false) } }
        // How long does a small task wait for the IO thread?
        val small = Promise.promise<Long>()
        io.runOnContext { small.complete((System.nanoTime() - t0) / 1_000_000) }
        val waitMs = small.future().await10()
        Future.all(replies).await10()
        val totalMs = (System.nanoTime() - t0) / 1_000_000
        val threads = TreeSet(replies.map { it.result() })
        println("%-32s -> %-9s %,5d ms on %d thread(s), a small task waited %,5d ms for the IO thread".format(
            signature, if (onIoThread) "IO_THREAD" else "WORKER", totalMs, threads.size, waitMs))
    }
    println("with a guard before the lookup:")
    for (signature in listOf("Uni<Price> price(...)", "@Blocking Uni<Price> price(...)")) {
        val t0 = System.nanoTime()
        val result = try {
            "ok on " + invoke(vertx, io, signature.startsWith("Uni")) { lookup(true) }.await10()
        } catch (e: Exception) {
            "${e.cause!!.javaClass.simpleName}: ${e.cause!!.message}"
        }
        println("%-32s -> %s, after %d ms".format(signature, result, (System.nanoTime() - t0) / 1_000_000))
    }
    vertx.close().await10()
}

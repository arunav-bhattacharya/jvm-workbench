package workbench.nio.l05

import io.vertx.core.DeploymentOptions
import io.vertx.core.Future
import io.vertx.core.ThreadingModel
import io.vertx.core.VerticleBase
import io.vertx.core.Vertx
import io.vertx.core.VertxOptions
import java.util.TreeSet
import java.util.concurrent.Callable
import java.util.concurrent.TimeUnit
import java.util.function.Supplier

/**
 * The worked example: a price desk with a lookup of 300 ms, six requests at the same moment, one event loop.
 * Four versions of the desk. For each one: the total time, the wait of a small task for the event loop, the threads.
 */
private fun lookup(parcel: String): String {               // in place of a database call: it blocks the thread for 300 ms
    Thread.sleep(300)
    return Thread.currentThread().name.replace("vert.x-", "")
}

private class KtDesk(val version: String) : VerticleBase() {
    override fun start(): Future<*> =
        vertx.eventBus().consumer<String>("desk.price") { msg ->
            // explicit types: an inferred Future type of Vert.x has the @Nullable of vertx-codegen, which is not on the classpath
            val job = Callable<String> { lookup(msg.body()) }
            when (version) {
                "executeBlocking(job)" ->                                              // ordered: one at a time
                    vertx.executeBlocking(job).onSuccess { name: String -> msg.reply(name) }
                "executeBlocking(job, false)" ->                                       // the jobs can overlap
                    vertx.executeBlocking(job, false).onSuccess { name: String -> msg.reply(name) }
                else -> msg.reply(lookup(msg.body()))                                  // on the thread of the context
            }
        }.completion()
}

private fun <T> Future<T>.await10(): T = toCompletionStage().toCompletableFuture().get(10, TimeUnit.SECONDS)

fun main() {
    for (version in listOf("on the event loop", "executeBlocking(job)", "executeBlocking(job, false)", "worker verticle x 4")) {
        val vertx = Vertx.vertx(VertxOptions().setEventLoopPoolSize(1))
        val options = if (version.startsWith("worker"))
            DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4)   // 4 lookups at the most
        else DeploymentOptions()
        vertx.deployVerticle(Supplier { KtDesk(version) }, options).await10()

        val t0 = System.nanoTime()
        val replies = List(6) { i -> vertx.eventBus().request<String>("desk.price", "parcel-$i") }
        // How long does a small task wait for the one event loop?
        val waitMs = Future.future<Long> { p -> vertx.runOnContext { p.complete((System.nanoTime() - t0) / 1_000_000) } }.await10()
        Future.all(replies).await10()
        val totalMs = (System.nanoTime() - t0) / 1_000_000
        val threads = TreeSet(replies.map { it.result().body() })
        println("%-28s 6 lookups x 300 ms -> %4d ms, a small task waited %4d ms for the loop, lookups on %s".format(version, totalMs, waitMs, threads))
        vertx.close().await10()
    }
}

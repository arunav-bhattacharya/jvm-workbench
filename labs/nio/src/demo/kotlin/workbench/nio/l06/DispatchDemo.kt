package workbench.nio.l06

import io.vertx.core.Context
import io.vertx.core.Future
import io.vertx.core.Promise
import io.vertx.core.Vertx
import java.util.concurrent.Callable
import java.util.concurrent.TimeUnit

/**
 * The rules of the Quarkus REST guide (3.40.1) for the thread of an endpoint, on a plain Vert.x. No Quarkus runs here.
 * For eight signatures: the thread that the rules select, and the thread that ran the body.
 */
private enum class Returns { PLAIN, UNI, MULTI, COMPLETION_STAGE, PUBLISHER, SUSPEND }
private enum class Marker { BLOCKING, NON_BLOCKING, RUN_ON_VIRTUAL_THREAD, TRANSACTIONAL }
private enum class Target { IO_THREAD, WORKER, VIRTUAL_THREAD }
private class Endpoint(val text: String, val returns: Returns, vararg val markers: Marker)

/** The first rule that matches selects the thread. */
private fun target(e: Endpoint): Target = when {
    Marker.RUN_ON_VIRTUAL_THREAD in e.markers -> Target.VIRTUAL_THREAD
    Marker.BLOCKING in e.markers -> Target.WORKER            // an explicit annotation wins
    Marker.NON_BLOCKING in e.markers -> Target.IO_THREAD
    Marker.TRANSACTIONAL in e.markers -> Target.WORKER       // the guide at 3.40.1: JTA blocks
    e.returns == Returns.PLAIN -> Target.WORKER              // the return type
    else -> Target.IO_THREAD
}

/** The request arrives on the IO thread. Then the body runs on the thread that the rules select. */
private fun <T : Any> invoke(vertx: Vertx, io: Context, virtualThreads: Thread.Builder, e: Endpoint, body: () -> T): Future<T> {
    val reply = Promise.promise<T>()
    io.runOnContext {
        when (target(e)) {
            Target.IO_THREAD -> reply.complete(body())                                          // no change of thread
            Target.WORKER -> {
                val task: Callable<T> = Callable { body() }
                vertx.executeBlocking(task, false).onComplete(reply)                             // the worker pool
            }
            Target.VIRTUAL_THREAD -> virtualThreads.start { reply.complete(body()) }            // a new virtual thread
        }
    }
    return reply.future()
}

fun main() {
    val vertx = Vertx.vertx()
    val io = vertx.getOrCreateContext()
    val virtualThreads = Thread.ofVirtual().name("vt-endpoint-", 0)
    val endpoints = listOf(
        Endpoint("Price price(String parcel)", Returns.PLAIN),
        Endpoint("Uni<Price> live(String parcel)", Returns.UNI),
        Endpoint("CompletionStage<Label> label(String id)", Returns.COMPLETION_STAGE),
        Endpoint("suspend fun track(id: String): Status", Returns.SUSPEND),
        Endpoint("@Blocking Uni<Price> archived(String parcel)", Returns.UNI, Marker.BLOCKING),
        Endpoint("@NonBlocking Price cached(String parcel)", Returns.PLAIN, Marker.NON_BLOCKING),
        Endpoint("@Transactional Uni<Void> record(Parcel p)", Returns.UNI, Marker.TRANSACTIONAL),
        Endpoint("@RunOnVirtualThread Report customs(String day)", Returns.PLAIN, Marker.RUN_ON_VIRTUAL_THREAD))
    for (e in endpoints) {
        val thread = invoke(vertx, io, virtualThreads, e) {
            Thread.currentThread().name + if (Thread.currentThread().isVirtual) " (virtual)" else ""
        }.toCompletionStage().toCompletableFuture().get(5, TimeUnit.SECONDS)
        println("%-46s -> %-14s the body ran on %s".format(e.text, target(e), thread))
    }
    vertx.close().toCompletionStage().toCompletableFuture().get()
}

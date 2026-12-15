package workbench.nio.l05

import io.vertx.core.Future
import io.vertx.core.VerticleBase
import io.vertx.core.Vertx
import java.util.TreeSet
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** A plain Int with no lock. Four threads add to it directly, and then through the handler of one verticle. */
private const val THREADS = 4
private const val EACH = 250_000
private var direct = 0                                       // no lock, no @Volatile

private class KtTally : VerticleBase() {
    var count = 0                                            // no lock: only the context of this verticle uses it
    val threads = TreeSet<String>()                          // a plain set, for the same reason

    override fun start(): Future<*> {
        vertx.eventBus().consumer<String>("tally.add") {
            count++
            threads.add(Thread.currentThread().name)
        }
        return vertx.eventBus().consumer<String>("tally.report") { msg ->
            msg.reply("%,d".format(count) + " of 1,000,000, handler threads $threads")
        }.completion()
    }
}

/** Start THREADS threads at the same moment. Each one runs the task EACH times. */
private fun fourThreads(task: () -> Unit) {
    val go = CountDownLatch(1)
    val senders = List(THREADS) {
        Thread {
            go.await()
            repeat(EACH) { task() }
        }.also { it.start() }
    }
    go.countDown()
    senders.forEach { it.join() }
}

private fun <T> Future<T>.await30(): T = toCompletionStage().toCompletableFuture().get(30, TimeUnit.SECONDS)

fun main() {
    println("4 threads, 250,000 increments each, a plain int with no lock")
    fourThreads { direct++ }
    println("direct from the 4 threads   -> count = %,d of 1,000,000".format(direct))

    val vertx = Vertx.vertx()
    vertx.deployVerticle(KtTally()).await30()
    fourThreads { vertx.eventBus().send("tally.add", "") }
    // The report is the last message of the context, so it runs after each add.
    println("in a handler of one verticle -> count = ${vertx.eventBus().request<String>("tally.report", "").await30().body()}")
    vertx.close().await30()
}

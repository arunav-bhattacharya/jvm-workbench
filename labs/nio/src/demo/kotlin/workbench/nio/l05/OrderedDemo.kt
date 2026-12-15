package workbench.nio.l05

import io.vertx.core.Future
import io.vertx.core.Vertx
import java.util.concurrent.Callable
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.TimeUnit

/** Two jobs for one parcel from one context: "weighed" takes 200 ms, and "shipped" takes 50 ms. Which one ends first? */
fun main() {
    val vertx = Vertx.vertx()
    for (ordered in listOf(true, false)) {
        val record = CopyOnWriteArrayList<String>()
        val weighed = Callable<String> { Thread.sleep(200); record.add("weighed"); "weighed" }
        val shipped = Callable<String> { Thread.sleep(50); record.add("shipped"); "shipped" }
        val context = vertx.getOrCreateContext()
        val both = Future.future<Unit> { done ->
            context.runOnContext {                                                  // the two calls come from one context
                Future.all(vertx.executeBlocking(weighed, ordered), vertx.executeBlocking(shipped, ordered))
                    .onComplete { done.complete() }
            }
        }
        both.toCompletionStage().toCompletableFuture().get(5, TimeUnit.SECONDS)
        println("ordered=%-5s -> the record of the parcel: %s".format(ordered, record))
    }
    vertx.close().toCompletionStage().toCompletableFuture().get()
}

package workbench.kotlin.l01.demo

import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executor
import java.util.concurrent.Executors

/** block runs in the Supplier, on a thread of the executor, so it needs crossinline. */
inline fun <T> timedAsync(label: String, executor: Executor, crossinline block: () -> T): CompletableFuture<T> =
    CompletableFuture.supplyAsync({ timed(label) { block() } }, executor)

fun main() {
    val nightShift = Executors.newSingleThreadExecutor { Thread(it, "night-shift") }
    val done = timedAsync("print", nightShift) { "printed on " + Thread.currentThread().name }
    println(done.get())
    nightShift.shutdown()
}

package workbench.executors.l06

import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executor
import java.util.concurrent.Executors

/** The receipt service: a call that is already asynchronous. It returns its own future. */
private fun receiptFor(amount: Int, io: Executor): CompletableFuture<String> =
    CompletableFuture.supplyAsync({
        Thread.sleep(100)
        "receipt for $amount USD"
    }, io)

/** Three ways to add a step to a CompletableFuture. The form of the step tells you which method to use. */
fun main() {
    Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        val six = CompletableFuture.completedFuture(6)

        // plain code, from a value to a value
        val amount = six.thenApply { n -> n * 7 }
        println("thenApply(n -> n * 7):        " + amount.join())

        // a step that returns a future, with thenApply: a future in a future
        val nested: CompletableFuture<CompletableFuture<String>> = amount.thenApply { n -> receiptFor(n, io) }
        val inner = nested.join()
        println("thenApply(receiptFor):        a " + inner.javaClass.simpleName + ", isDone=" + inner.isDone)

        // the same step with thenCompose: one future
        val flat: CompletableFuture<String> = amount.thenCompose { n -> receiptFor(n, io) }
        println("thenCompose(receiptFor):      " + flat.join())

        // two futures, and a step that needs the two results
        val price = CompletableFuture.supplyAsync({ Thread.sleep(100); 100 }, io)
        val tax = CompletableFuture.supplyAsync({ Thread.sleep(100); 8 }, io)
        val total = price.thenCombine(tax) { p, t -> p + t }
        println("price.thenCombine(tax, sum):  " + total.join())
    }
}

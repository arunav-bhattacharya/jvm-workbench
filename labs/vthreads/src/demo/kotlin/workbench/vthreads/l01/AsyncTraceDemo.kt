package workbench.vthreads.l01

import java.util.concurrent.CompletableFuture
import java.util.concurrent.CompletionException
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

/**
 * One checkout fails at the bank, in three styles: blocking code on a platform thread,
 * an async chain on a pool, and the same blocking code on a virtual thread.
 * Each style prints the stack trace of the failure, one frame for each line.
 */
private fun reserve(basket: String): String = "stock for $basket"

private fun charge(basket: String, stock: String): String =
    throw IllegalStateException("the bank said no to $basket")

// blocking: one thread runs the full checkout
private fun checkout(basket: String): String {
    val stock = reserve(basket)
    return charge(basket, stock)
}

private fun handle(basket: String): String = checkout(basket)

// async: each step runs on a pool thread that is free at that time
private fun checkoutAsync(basket: String, pool: ExecutorService): CompletableFuture<String> =
    CompletableFuture.supplyAsync({ reserve(basket) }, pool)
        .thenApplyAsync({ stock -> charge(basket, stock) }, pool)

private fun handleAsync(basket: String, pool: ExecutorService): CompletableFuture<String> =
    checkoutAsync(basket, pool)

fun main() {
    try {
        handle("basket-7")
    } catch (e: IllegalStateException) {
        print("blocking code, platform thread", e)
    }

    try {
        Executors.newFixedThreadPool(4).use { pool -> handleAsync("basket-7", pool).join() }
    } catch (e: CompletionException) {
        print("async chain, pool of 4", e.cause!!)
    }

    Thread.startVirtualThread {
        try {
            handle("basket-7")
        } catch (e: IllegalStateException) {
            print("blocking code, virtual thread", e)
        }
    }.join()
}

private fun print(style: String, e: Throwable) {
    println("$style: ${e.message}")
    for (frame in e.stackTrace) {
        println("    at ${frame.className.substringAfterLast('.')}.${frame.methodName}")
    }
}

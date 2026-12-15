package workbench.flows.l02

import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext

/** The first line of the message of an exception, with its class. */
fun short(e: Throwable) = "${e::class.simpleName}: ${e.message?.lineSequence()?.first()}"

/** Each block breaks one rule of flow { }, and prints what the next emit throws. */
fun main() = runBlocking {
    println("=== check 1: the collector is cancelled")
    coroutineScope {
        launch {
            flow {
                emit("soup")
                try { emit("salad") } catch (e: Throwable) { println("  emit(salad) threw ${short(e)}"); throw e }
            }.collect { dish ->
                println("  eat $dish")
                cancel()                                  // the diner leaves, and does not pause
            }
        }
    }

    println("=== check 2: an earlier emit threw")
    try {
        flow {
            try { emit("soup") } catch (e: IllegalArgumentException) { println("  caught ${short(e)}") }
            emit("salad")
        }.collect { dish -> require(dish != "soup") { "too salty: $dish" } }
    } catch (e: IllegalStateException) {
        println("  collect threw ${short(e)}")
    }

    println("=== check 3: the context of emit is not the context of collect")
    try {
        flow {
            emit("soup")
            withContext(CoroutineName("tasting")) {
                println("  inside withContext on thread ${Thread.currentThread().name}")
                emit("salad")
            }
        }.collect { dish -> println("  eat $dish on thread ${Thread.currentThread().name}") }
    } catch (e: IllegalStateException) {
        println("  collect threw ${short(e)}")
    }

    println("=== the order: an earlier emit threw, and the next emit is in a different context")
    try {
        flow {
            try { emit("soup") } catch (e: IllegalArgumentException) { println("  caught ${short(e)}") }
            withContext(CoroutineName("tasting")) { emit("salad") }
        }.collect { dish -> require(dish != "soup") { "too salty: $dish" } }
    } catch (e: IllegalStateException) {
        println("  collect threw ${short(e)}")
    }
}

package workbench.coroutines.l09

import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.runBlocking
import java.util.concurrent.CopyOnWriteArrayList

/** An oven probe with a listener API. Its own thread calls each listener with a new reading, each 50 ms. */
private class TickProbe {
    val listeners = CopyOnWriteArrayList<(Int) -> Unit>()

    /** Adds a listener, and returns the function that removes it. */
    fun register(listener: (Int) -> Unit): () -> Unit {
        listeners += listener
        return { listeners -= listener }
    }

    init {
        Thread.ofPlatform().daemon().name("probe").start {
            var celsius = 50
            while (true) { Thread.sleep(50); celsius += 4; for (listener in listeners) listener(celsius) }
        }
    }
}

/** Correct: the block waits in awaitClose until the collector stops, and then removes the listener. */
private fun TickProbe.readings(): Flow<String> = callbackFlow {
    val unregister = register { celsius -> trySend("$celsius C from the thread ${Thread.currentThread().name}") }
    awaitClose { unregister() }
}

/** Wrong: the block ends directly after register, and nothing removes the listener. */
private fun TickProbe.readingsWithNoAwaitClose(): Flow<String> = callbackFlow {
    register { celsius -> trySend("$celsius C from the thread ${Thread.currentThread().name}") }
}

fun main() = runBlocking {
    val probe = TickProbe()
    val three = probe.readings().take(3).toList()
    println("with awaitClose, collected on the thread ${Thread.currentThread().name}:")
    three.forEach { println("  $it") }
    println("  listeners left: ${probe.listeners.size}")

    println("with no awaitClose:")
    try {
        println("  ${probe.readingsWithNoAwaitClose().take(3).toList()}")
    } catch (e: IllegalStateException) {
        println("  ${e::class.simpleName}: ${e.message}")
    }
    println("  listeners left: ${probe.listeners.size}")
}

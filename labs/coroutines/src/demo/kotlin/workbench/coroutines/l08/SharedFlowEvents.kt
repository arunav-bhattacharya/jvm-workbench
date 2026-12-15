package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/** Rings the bell five times with tryEmit. The one listener needs 50 ms to write each ring in the log. */
suspend fun tryFive(label: String, events: MutableSharedFlow<String>) = coroutineScope {
    val received = mutableListOf<String>()
    val listener = launch(start = CoroutineStart.UNDISPATCHED) {
        events.collect { delay(50); received += it }
    }
    val accepted = (1..5).map { events.tryEmit("e$it") }
    delay(400)
    listener.cancel()
    println("%-40s tryEmit: %s  received: %s".format(label, accepted, received))
}

/** Rings the bell five times with emit, and measures how long each emit took. */
suspend fun emitFive(label: String, events: MutableSharedFlow<String>) = coroutineScope {
    val received = mutableListOf<String>()
    val listener = launch(start = CoroutineStart.UNDISPATCHED) {
        events.collect { delay(50); received += it }
    }
    val took = (1..5).map {
        val before = System.nanoTime()
        events.emit("e$it")                       // waits when the bell has no room
        (System.nanoTime() - before) / 1_000_000
    }
    delay(400)
    listener.cancel()
    println("%-40s emit took: %s ms  received: %s".format(label, took, received))
}

/**
 * With no argument: tryEmit, which does not wait. With the argument "emit": emit, which waits.
 * The last line is about replay: what a new subscriber gets first.
 */
fun main(args: Array<String>) = runBlocking {
    if (args.firstOrNull() == "emit") {
        emitFive("default (no replay, no buffer)", MutableSharedFlow())
        emitFive("extraBufferCapacity = 2", MutableSharedFlow(extraBufferCapacity = 2))
        return@runBlocking
    }
    tryFive("default (no replay, no buffer)", MutableSharedFlow())
    tryFive("extraBufferCapacity = 2", MutableSharedFlow(extraBufferCapacity = 2))
    tryFive("extraBufferCapacity = 2, DROP_OLDEST", MutableSharedFlow(extraBufferCapacity = 2, onBufferOverflow = BufferOverflow.DROP_OLDEST))
    tryFive("extraBufferCapacity = 64", MutableSharedFlow(extraBufferCapacity = 64))

    // replay: what a subscriber that arrives later gets first
    val replayed = MutableSharedFlow<String>(replay = 2)
    (1..5).forEach { replayed.emit("e$it") } // no subscribers yet
    println("a late subscriber to replay = 2 first gets: ${replayed.replayCache}")
}

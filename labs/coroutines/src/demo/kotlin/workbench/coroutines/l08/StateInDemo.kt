package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

private var t0 = 0L
private fun at(msg: String) = println("%5d ms  %s".format((System.nanoTime() - t0) / 1_000_000, msg))

/**
 * Two screens collect one shared thermometer from 200 ms to 450 ms. The demo prints when the reading starts and stops.
 * Arguments: none (WhileSubscribed with a stop timeout of 300 ms), "eagerly", "lazily", "again" (a screen comes back after the stop), or "soon" (a screen comes back before the stop).
 */
fun main(args: Array<String>) = runBlocking {
    t0 = System.nanoTime()
    val started = when (args.firstOrNull()) {
        "eagerly" -> SharingStarted.Eagerly
        "lazily" -> SharingStarted.Lazily
        else -> SharingStarted.WhileSubscribed(stopTimeoutMillis = 300)   // also for the arguments "again" and "soon"
    }
    // a cold flow that reads the oven thermometer each 100 ms
    val readings = flow {
        var n = 0
        while (true) { emit(180 + n++); delay(100) }
    }.onStart { at("thermometer: reading started") }.onCompletion { at("thermometer: reading stopped") }

    val appScope = CoroutineScope(SupervisorJob() + Dispatchers.Default) // the owner of the sharing
    val temperature = readings.stateIn(appScope, started, initialValue = 0)
    at("stateIn returned; waiting 200 ms before the first screen")
    delay(200)

    val hall = launch { temperature.collect { } }
    val kitchen = launch { temperature.collect { } }
    at("two screens subscribed")
    delay(250)
    hall.cancel(); kitchen.cancel()
    at("both screens left; temperature.value = ${temperature.value}")
    if (args.firstOrNull() == "soon") {
        delay(100)   // a screen comes back before the stop timeout of 300 ms ends
        temperature.take(3).collect { at("a screen that came back gets $it") }
        at("that screen left")
    }
    delay(500)
    if (args.firstOrNull() == "again") {
        // a screen comes back after the reading stopped
        temperature.take(3).collect { at("a screen that came back gets $it") }
    }
    at("done")
    appScope.cancel()
}

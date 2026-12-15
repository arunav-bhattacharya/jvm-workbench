@file:OptIn(ExperimentalCoroutinesApi::class)

package workbench.flows.l01

import kotlin.time.Duration
import kotlin.time.TimeSource
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.testTimeSource

/** A toy operator with the form of map: it measures the time of the emit call below it. */
fun <T> ToyFlow<T>.timeDownstream(clock: TimeSource, record: (value: T, took: Duration) -> Unit): ToyFlow<T> =
    toyFlow {
        this@timeDownstream.collect { value ->
            val mark = clock.markNow()        // 1. start the clock
            emit(value)                       // 2. each operator below, and the collector
            record(value, mark.elapsedNow())  // 3. stop it when the downstream returns
        }
    }

// The cook needs 100 ms for each dish, the helper 50 ms for the sauce, and the diner 300 ms to eat.
// runTest runs on virtual time, so each number is exact.
fun main() = runTest {
    val cook = toyFlow { for (i in 1..3) { delay(100); emit("dish-$i") } }
    val log = { dish: String, took: Duration -> println("  emit($dish) took ${took.inWholeMilliseconds} ms") }

    println("=== the timer is directly above the diner")
    cook.map { delay(50); it }.timeDownstream(testTimeSource, log).collect { delay(300) }

    println("=== the timer is above the helper with the sauce")
    cook.timeDownstream(testTimeSource, log).map { delay(50); it }.collect { delay(300) }

    println("total ${testScheduler.currentTime} ms of virtual time for the two dinners")
}

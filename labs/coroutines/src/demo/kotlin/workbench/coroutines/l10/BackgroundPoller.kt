package workbench.coroutines.l10

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import kotlin.time.Duration.Companion.seconds

/** A loop that reads the oven probe each second, and never ends. Where does a test start it? */
@OptIn(ExperimentalCoroutinesApi::class)
fun main() {
    var polls = 0
    var t0 = System.nanoTime()
    runTest {
        backgroundScope.launch { while (true) { delay(1_000); polls++ } }
        advanceTimeBy(5_500)
        println("backgroundScope: $polls polls after advanceTimeBy(5_500)")
        advanceUntilIdle()   // only background work is left, so the clock stays
        println("backgroundScope: $polls polls after advanceUntilIdle(), virtual $currentTime ms")
    }
    println("backgroundScope: runTest returned after ${(System.nanoTime() - t0) / 1_000_000} real ms")

    polls = 0
    t0 = System.nanoTime()
    try {
        runTest(timeout = 2.seconds) {
            launch { while (true) { delay(1_000); polls++ } }   // a child of the test: runTest waits for it
            advanceTimeBy(5_500)
            println("test body:       $polls polls after advanceTimeBy(5_500)")
        }
    } catch (e: Throwable) {
        println("test body:       ${e::class.simpleName} after ${(System.nanoTime() - t0) / 1_000_000} real ms, and %,d polls".format(polls))
        println("                 ${e.message?.substringBefore(": [")}")
    }
}

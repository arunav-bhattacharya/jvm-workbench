package workbench.coroutines.l10

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import java.io.IOException

/** Orders bread, and tries again when the line is busy: 5 attempts at most, with waits of 200, 400, 800 and 1,600 ms. */
private suspend fun orderWithRetry(call: suspend () -> String): String {
    var wait = 200L
    repeat(4) {
        try {
            return call()
        } catch (e: IOException) {
            delay(wait)        // a cancel in this wait ends the loop
            wait *= 2
        }
    }
    return call()
}

/** The same loop with runCatching around the attempt and the wait. runCatching also catches the cancel. */
private suspend fun orderWithRunCatching(call: suspend () -> String): String {
    var wait = 200L
    repeat(4) {
        runCatching { return call() }.onFailure { runCatching { delay(wait) } }
        wait *= 2
    }
    return call()
}

@OptIn(ExperimentalCoroutinesApi::class)
fun main() {
    fun realSince(t0: Long) = (System.nanoTime() - t0) / 1_000_000
    runTest { }   // the start of the test library, so that the times below do not include it

    // 1. A test on real time: the bakery answers at attempt 4
    var t0 = System.nanoTime()
    val realAt = mutableListOf<Long>()
    runBlocking {
        orderWithRetry { realAt += realSince(t0); if (realAt.size < 4) throw IOException("busy") else "ticket 42" }
    }
    println("runBlocking: attempts at $realAt real ms, the test took ${realSince(t0)} real ms")

    // 2. The same test on the virtual clock
    t0 = System.nanoTime()
    val virtualAt = mutableListOf<Long>()
    runTest {
        orderWithRetry { virtualAt += currentTime; if (virtualAt.size < 4) throw IOException("busy") else "ticket 42" }
    }
    println("runTest:     attempts at $virtualAt virtual ms, the test took ${realSince(t0)} real ms")

    // 3. A cancel in the wait after attempt 2 must stop the retries
    runTest {
        var calls = 0
        val job = launch { orderWithRetry { calls++; throw IOException("busy") } }
        advanceTimeBy(300)     // attempts at 0 and 200 ms; the loop now waits until 600 ms
        job.cancel()
        advanceUntilIdle()
        println("cancel at 300 ms, orderWithRetry:       $calls attempts")
    }
    runTest {
        var calls = 0
        val job = launch { runCatching { orderWithRunCatching { calls++; throw IOException("busy") } } }
        advanceTimeBy(300)
        job.cancel()
        advanceUntilIdle()
        println("cancel at 300 ms, orderWithRunCatching: $calls attempts")
    }
}

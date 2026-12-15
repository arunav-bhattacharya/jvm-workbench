package workbench.flows.l04

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withContext

// A drawing on the oven screen that is cancelled must wipe the half-drawn number first. The wipe takes
// 50 ms (or the first argument), and it cannot be cancelled. The times are virtual: the clock of runTest.
private fun screenTimeline(wipeMs: Long) = runTest {
    val t = { testScheduler.currentTime }
    flow { for (tick in 1..3) { delay(100); println("t=${t()} emit $tick"); emit(tick) } }
        .collectLatest { tick ->
            println("t=${t()} start $tick")
            try {
                delay(300); println("t=${t()} done $tick")
            } catch (e: CancellationException) {
                println("t=${t()} cancelled $tick (${e::class.simpleName})")
                withContext(NonCancellable) { delay(wipeMs) }      // wipe the half-drawn number
                println("t=${t()} cleanup of $tick finished")
                throw e
            }
        }
}

fun main(args: Array<String>) {
    val wipeMs = args.firstOrNull()?.toLong() ?: 50L
    println("=== collectLatest with a cleanup of $wipeMs ms: cancel the old block, wait for it, start the new one")
    screenTimeline(wipeMs)
}

package workbench.flows.l04

import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.channels.BufferOverflow.DROP_OLDEST
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.runTest

// toString() of a channel flow shows its capacity and its policy. It is a debug aid, and not an API.
private fun label(f: Flow<*>) = f.toString().substringAfterLast(" -> ").substringAfter("[").substringBefore("]")

// 200 readings come while the oven screen holds reading 1. Which readings does the screen show after that?
private suspend fun stuck(name: String, op: (Flow<Int>) -> Flow<Int>) = coroutineScope {
    val free = CompletableDeferred<Unit>()
    val seen = mutableListOf<Int>()
    val readings = flow { for (tick in 1..200) emit(tick) }
    val screen = launch { op(readings).collect { seen += it; if (seen.size == 1) free.await() } }
    delay(100)
    free.complete(Unit); screen.join()
    val shown = if (seen.size > 6) "${seen.take(2)} ... ${seen.takeLast(2)}" else "$seen"
    println("%-40s showed %3d: %-22s %s".format(name, seen.size, shown, label(op(readings))))
}

// Three readings, one each 100 ms, into conflate(). The screen draws one reading in drawMs. Virtual time.
private fun drawing(drawMs: Long) = runTest {
    val shown = mutableListOf<Int>()
    flow { for (tick in 1..3) { delay(100); emit(tick) } }
        .conflate()
        .collect { delay(drawMs); shown += it }
    println("a drawing of %3d ms: showed %-10s done at %d ms".format(drawMs, shown, testScheduler.currentTime))
}

fun main() {
    println("=== 200 readings while the screen holds reading 1")
    runBlocking {
        stuck("conflate()") { it.conflate() }
        stuck("buffer(Channel.CONFLATED)") { it.buffer(Channel.CONFLATED) }
        stuck("buffer(onBufferOverflow = DROP_OLDEST)") { it.buffer(onBufferOverflow = DROP_OLDEST) }
        stuck("buffer(64, DROP_OLDEST)") { it.buffer(64, DROP_OLDEST) }
    }
    println("=== conflate() and a screen that draws: three readings, one each 100 ms")
    drawing(300)
    drawing(50)
}

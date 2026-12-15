package workbench.flows.l04

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.mapLatest
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.test.runTest

// Three readings, one each 100 ms. A drawing takes 300 ms. Which readings does the screen show, and when
// is it done? The times are virtual: the clock of runTest.
private fun readings() = flow { for (tick in 1..3) { delay(100); emit(tick) } }
private suspend fun draw(reading: Int): Int { delay(300); return reading }

private fun pipeline(label: String, chain: (Flow<Int>) -> Flow<Int>) = runTest {
    val shown = chain(readings()).toList()
    println("%-30s showed %-10s done at %4d ms".format(label, shown, testScheduler.currentTime))
}

@OptIn(ExperimentalCoroutinesApi::class)                 // mapLatest is experimental in 1.11.0
fun main() {
    pipeline("map { draw(it) }") { f -> f.map { draw(it) } }
    pipeline("buffer(0).map { draw(it) }") { f -> f.buffer(0).map { draw(it) } }
    pipeline("buffer().map { draw(it) }") { f -> f.buffer().map { draw(it) } }
    pipeline("conflate().map { draw(it) }") { f -> f.conflate().map { draw(it) } }
    pipeline("mapLatest { draw(it) }") { f -> f.mapLatest { draw(it) } }
}

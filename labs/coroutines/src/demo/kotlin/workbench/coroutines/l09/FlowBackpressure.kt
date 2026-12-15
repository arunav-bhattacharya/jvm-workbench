package workbench.coroutines.l09

import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.runBlocking
import kotlin.system.measureTimeMillis

/** Three readings from the oven probe, 100 ms apart. */
fun ovenReadings(): Flow<Int> = flow {
    for (i in 1..3) { delay(100); emit(i) }
}

fun main(args: Array<String>) = runBlocking {
    // the collector draws one reading on the screen of the fridge: 300 ms, or the number of the argument
    val draw = args.firstOrNull()?.toLong() ?: 300
    val plain = measureTimeMillis { ovenReadings().collect { delay(draw); print("$it ") } }
    println(" plain:         $plain ms")
    val buffered = measureTimeMillis { ovenReadings().buffer().collect { delay(draw); print("$it ") } }
    println(" buffer():      $buffered ms")
    val conflated = measureTimeMillis { ovenReadings().conflate().collect { delay(draw); print("$it ") } }
    println(" conflate():    $conflated ms")
    val latest = measureTimeMillis {
        ovenReadings().collectLatest { print("start $it, "); delay(draw); print("done $it ") }
    }
    println(" collectLatest: $latest ms")
}

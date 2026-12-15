package workbench.flows.l04

import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.cancellable
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.yield

// A collector cancels its own coroutine when it gets value 3. How many values come after that?
private suspend fun selfCancel(label: String, f: Flow<Int>, suspends: Boolean = false) = coroutineScope {
    val seen = mutableListOf<Int>()
    launch {
        f.collect {
            seen += it
            if (it == 3) cancel()
            if (suspends) yield()                       // a suspension point: the cancel shows here
        }
    }.join()
    println("%-34s got %2d values in all: %2d after the cancel at 3".format(label, seen.size, seen.size - 3))
}

fun main() = runTest {
    val src = flow { for (i in 1..100) emit(i) }
    println("=== a collector that does not suspend")
    selfCancel("flow { }", src)
    selfCancel("flow { }.buffer(10)", src.buffer(10))
    selfCancel("flow { }.buffer()", src.buffer())
    selfCancel("flow { }.buffer().cancellable()", src.buffer().cancellable())
    println("=== a collector that calls yield() after each value")
    selfCancel("flow { }.buffer()", src.buffer(), suspends = true)
}

package workbench.coroutines.l08

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import java.util.concurrent.atomic.AtomicInteger

/** 8 helpers on Default each add 1 plate to a shared count 100,000 times. */
suspend fun countPlates(label: String, add: (MutableStateFlow<Long>) -> Unit) {
    val platesServed = MutableStateFlow(0L)
    coroutineScope {
        repeat(8) { launch(Dispatchers.Default) { repeat(100_000) { add(platesServed) } } }
    }
    println("%-38s expected 800000, got %d".format(label, platesServed.value))
}

/** 8 helpers on Default each try to serve each of 100,000 dishes. One helper can serve one dish. */
suspend fun serveDishes(label: String, serve: (MutableStateFlow<String>) -> Boolean) {
    val dishes = List(100_000) { MutableStateFlow("COOKING") }
    val served = AtomicInteger()
    coroutineScope {
        repeat(8) { launch(Dispatchers.Default) { for (dish in dishes) if (serve(dish)) served.incrementAndGet() } }
    }
    println("%-38s expected 100000 times true, got %d".format(label, served.get()))
}

fun main() = runBlocking {
    countPlates("value = value + 1") { it.value = it.value + 1 }             // read, then write: loses updates
    countPlates("update { it + 1 }") { it.update { plates -> plates + 1 } }  // compare-and-set in a loop

    serveDishes("if (value == COOKING) value = SERVED") {                    // check, then act: two helpers can win
        if (it.value == "COOKING") { it.value = "SERVED"; true } else false
    }
    serveDishes("compareAndSet(COOKING, SERVED)") { it.compareAndSet("COOKING", "SERVED") }   // one helper wins
}

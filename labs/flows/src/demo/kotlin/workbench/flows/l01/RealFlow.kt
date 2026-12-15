package workbench.flows.l01

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.FlowCollector
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.runBlocking

/** A toy flow as a Flow of the library: the two interfaces have the same form, so one call joins them. */
fun <T> ToyFlow<T>.asFlow(): Flow<T> = object : Flow<T> {
    override suspend fun collect(collector: FlowCollector<T>) = this@asFlow.collect { value -> collector.emit(value) }
}

fun main() = runBlocking {
    val card = listOf("soup", "salad", "roast")

    println("=== FlowCollector is a fun interface: a lambda is a collector")
    val diner = FlowCollector<String> { dish -> println("eat     $dish") }
    val dinner: Flow<String> = flow {
        for (dish in card) {
            println("cook    $dish")
            emit(dish)
            println("emit($dish) returned")
        }
    }
    dinner.collect(diner)

    println("=== a toy flow as a Flow: the operators of the library run on it")
    val toy = toyFlow { for (dish in card) emit(dish) }
    println(toy.asFlow().map { it.uppercase() }.toList())
}

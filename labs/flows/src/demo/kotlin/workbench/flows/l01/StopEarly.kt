package workbench.flows.l01

import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.runBlocking

class DinerIsFull : Exception("no more dishes")

/** The diner wants two of four dishes. The only way to stop the cook is an exception that goes back through emit. */
fun main() = runBlocking {
    val card = listOf("soup", "salad", "roast", "cake")

    println("=== the toy flow: the collector throws after dish 2")
    val dinner = toyFlow {
        try {
            for (dish in card) {
                println("cook    $dish")
                emit(dish)
                println("emit($dish) returned")
            }
        } finally {
            println("cook    finally: the stove is off")
        }
    }
    var eaten = 0
    try {
        dinner.collect { dish ->
            println("eat     $dish")
            if (++eaten == 2) throw DinerIsFull()
        }
        println("collect returned")
    } catch (e: DinerIsFull) {
        println("collect threw ${e::class.simpleName}: ${e.message}")
    }

    println("=== kotlinx flow { } with take(2)")
    flow {
        try {
            for (dish in card) {
                println("cook    $dish")
                emit(dish)
                println("emit($dish) returned")
            }
        } catch (e: Exception) {
            println("cook    emit threw ${e::class.simpleName}")
            throw e
        } finally {
            println("cook    finally: the stove is off")
        }
    }.take(2).collect { dish -> println("eat     $dish") }
    println("collect returned")
}

@file:OptIn(ExperimentalCoroutinesApi::class)

package workbench.flows.l01

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.test.runTest

// A cook who needs 100 ms to cook each dish and a diner who needs 300 ms to eat it.
// runTest runs on virtual time: delay() moves a fake clock, so the numbers are exact and the
// program finishes at once.
// Other times: -Pargs='100 50' is a cook of 100 ms and a diner of 50 ms. A third number is the number of dishes.
fun main(args: Array<String>) = runTest {
    val cook = args.getOrNull(0)?.toLong() ?: 100L
    val diner = args.getOrNull(1)?.toLong() ?: 300L
    val dishes = args.getOrNull(2)?.toInt() ?: 3
    val t = { testScheduler.currentTime }
    println("cook $cook ms for each dish, diner $diner ms for each dish, $dishes dishes")

    println("=== the toy flow")
    toyFlow {
        for (id in 1..dishes) {
            delay(cook)
            println("  t=%4d emit %d".format(t(), id))
            emit(id)
        }
    }.collect { id ->
        delay(diner)
        println("  t=%4d eaten  %d".format(t(), id))
    }
    val toyEnd = t()
    println("  total ${toyEnd} ms")

    println("=== kotlinx flow { }")
    flow {
        for (id in 1..dishes) {
            delay(cook)
            println("  t=%4d emit %d".format(t() - toyEnd, id))
            emit(id)
        }
    }.collect { id ->
        delay(diner)
        println("  t=%4d eaten  %d".format(t() - toyEnd, id))
    }
    println("  total ${t() - toyEnd} ms")
}

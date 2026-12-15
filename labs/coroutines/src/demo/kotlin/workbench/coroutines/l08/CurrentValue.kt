package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/**
 * A board with the soup of today. The cook changes the board when no collector is there.
 * Then two collectors start, one after the other. The demo prints what each collector gets.
 */
fun main() = runBlocking {
    val board = MutableStateFlow("tomato")
    println("no collector yet: value = ${board.value}, collectors = ${board.subscriptionCount.value}")
    board.value = "leek"
    board.value = "pea"
    println("two changes with no collector: value = ${board.value}")

    val hall = launch(start = CoroutineStart.UNDISPATCHED) {
        board.collect { println("   the hall gets $it") }
        println("   the hall: collect returned")   // does not print: a StateFlow does not complete
    }
    board.value = "onion"
    delay(50)

    val kitchen = launch(start = CoroutineStart.UNDISPATCHED) {
        board.collect { println("   the kitchen gets $it") }
    }
    delay(50)
    println("collectors = ${board.subscriptionCount.value}")
    delay(200)
    println("200 ms later: the hall is active = ${hall.isActive}, the kitchen is active = ${kitchen.isActive}")
    hall.cancel(); kitchen.cancel()
}

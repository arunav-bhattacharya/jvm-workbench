package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/**
 * A bell with four rings. Ring e0 has no listener. One listener is there from ring e1, and one comes after ring e2.
 * With the argument "replay", the bell keeps the last ring for a new listener.
 */
fun main(args: Array<String>) = runBlocking {
    val replay = if (args.firstOrNull() == "replay") 1 else 0
    val bell = MutableSharedFlow<String>(replay = replay)
    println("the bell has replay = $replay")

    val taken = bell.tryEmit("e0")
    println("ring e0: tryEmit returned $taken, listeners = ${bell.subscriptionCount.value}")

    val early = mutableListOf<String>()
    val late = mutableListOf<String>()
    val first = launch(start = CoroutineStart.UNDISPATCHED) { bell.collect { early += it } }
    bell.emit("e1")
    bell.emit("e2")
    val second = launch(start = CoroutineStart.UNDISPATCHED) { bell.collect { late += it } }
    bell.emit("e3")
    delay(100)

    println("the listener from ring e1 got     $early")
    println("the listener who came after e2 got $late")
    first.cancel(); second.cancel()
}

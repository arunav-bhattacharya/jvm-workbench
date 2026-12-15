package workbench.patterns.l11

import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import java.util.concurrent.ConcurrentHashMap

// Guarded suspension: the counter waits until the courier confirms a pickup, or stops after a time limit.

class Confirmations {
    private val pending = ConcurrentHashMap<String, CompletableDeferred<String>>()

    private fun slot(orderNo: String) = pending.computeIfAbsent(orderNo) { CompletableDeferred() }

    suspend fun await(orderNo: String, millis: Long): String {
        try {
            return withTimeout(millis) { slot(orderNo).await() }             // the coroutine waits, and no thread does
        } finally {
            pending.remove(orderNo)
        }
    }

    fun confirm(orderNo: String, courier: String) { slot(orderNo).complete(courier) }   // also good before the wait
}

fun main() = runBlocking<Unit> {
    val confirmations = Confirmations()
    launch {
        delay(50)
        confirmations.confirm("7781", "Pedal Post")
    }
    println("7781: ${confirmations.await("7781", 1_000)}")

    confirmations.confirm("7782", "Big Blue Vans")                           // the answer comes first
    println("7782: ${confirmations.await("7782", 1_000)}")

    try {
        confirmations.await("7783", 100)                                     // nobody confirms
    } catch (e: TimeoutCancellationException) {
        println("7783: no answer in 100 ms")
    }
}

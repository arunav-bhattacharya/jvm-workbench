package workbench.flows.l03

import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.produceIn
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeoutOrNull

/** produceIn starts a coroutine in your scope that collects the flow, and returns the channel. Nobody has to receive. */
fun main() = runBlocking {
    println("=== produceIn: the upstream runs before a receive call")
    t0 = System.currentTimeMillis()
    coroutineScope {
        val hatch = flow { at("upstream started"); for (i in 1..4) { emit(i); at("emitted $i") } }
            .buffer(1)
            .produceIn(this)
        at("produceIn returned a ReceiveChannel")
        delay(100)
        at("receive: ${hatch.receive()}")
        hatch.cancel()
        at("cancelled the channel")
    }
    at("the scope ended")

    println("=== the same, with no cancel: does the scope end in 300 ms?")
    t0 = System.currentTimeMillis()
    val ended = withTimeoutOrNull(300) {
        coroutineScope {
            val hatch = flow { for (i in 1..4) emit(i) }.buffer(1).produceIn(this)
            at("receive: ${hatch.receive()}")
        }
        true
    }
    at(if (ended == true) "the scope ended" else "the scope did not end: the timeout cancelled it")
}

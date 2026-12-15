package workbench.coroutines.l09

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.channels.ClosedReceiveChannelException
import kotlinx.coroutines.channels.ClosedSendChannelException
import kotlinx.coroutines.channels.ReceiveChannel
import kotlinx.coroutines.channels.produce
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeoutOrNull

/** The helper serves each plate that comes through the hatch. The demo stops the helper after 1,000 ms. */
private suspend fun serveAll(label: String, hatch: ReceiveChannel<Int>) {
    val t0 = System.nanoTime()
    val served = mutableListOf<Int>()
    val ended = withTimeoutOrNull(1_000) {
        for (plate in hatch) served += plate // ends only when the hatch is closed and empty
        true
    }
    val ms = (System.nanoTime() - t0) / 1_000_000
    val end = if (ended == true) "the loop ended after $ms ms" else "the helper still waited after $ms ms"
    println("%-22s served %s, %s".format(label, served, end))
}

@OptIn(ExperimentalCoroutinesApi::class) // produce is experimental
fun main() = runBlocking {
    // 1. the cook sends three plates, one each 100 ms, and says nothing
    val silent = Channel<Int>()
    launch { for (plate in 1..3) { delay(100); silent.send(plate) } }
    serveAll("no close()", silent)

    // 2. the cook closes the hatch after the last plate
    val closed = Channel<Int>()
    launch { for (plate in 1..3) { delay(100); closed.send(plate) }; closed.close() }
    serveAll("close()", closed)

    // 3. produce closes its channel when its block ends
    serveAll("produce { }", produce { for (plate in 1..3) { delay(100); send(plate) } })

    // 4. plates that wait in the channel at close() are not lost
    val shelf = Channel<Int>(capacity = 3)
    for (plate in 1..3) shelf.send(plate)
    shelf.close()
    serveAll("close(), 3 plates wait", shelf)

    // 5. a closed channel accepts no plate, and an empty closed channel gives none
    try { closed.send(4) } catch (e: ClosedSendChannelException) { println("send after close():      ${e::class.simpleName}: ${e.message}") }
    try { closed.receive() } catch (e: ClosedReceiveChannelException) { println("receive after close():   ${e::class.simpleName}: ${e.message}") }
    println("trySend after close():   isClosed = ${closed.trySend(5).isClosed}")
}

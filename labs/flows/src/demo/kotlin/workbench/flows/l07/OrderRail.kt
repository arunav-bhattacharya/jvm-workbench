package workbench.flows.l07

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.SharingCommand
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.shareIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest

// The worked example: one order rail for two stations. An order leaves the rail when it is read, so the read is
// shared. An order comes each 100 ms. The grill starts at 250 ms, the dessert station at 520 ms. Virtual time.

// 1. a strategy that counts the subscribers
private val bothStations = SharingStarted { count ->
    count.map { if (it >= 2) SharingCommand.START else SharingCommand.STOP }
}

private fun rail(label: String, started: SharingStarted) = runTest {
    var next = 0
    val orders = flow { while (true) { delay(100); emit("order-${next++}") } }
    val shared = orders.shareIn(backgroundScope, started)          // replay = 0
    val grill = mutableListOf<String>()
    val desserts = mutableListOf<String>()
    backgroundScope.launch { delay(250); shared.collect { grill += it } }
    backgroundScope.launch { delay(520); shared.collect { desserts += it } }
    delay(760)
    println("  %-18s grill=%s  desserts=%s".format(label, grill, desserts))
}

// 2. how far does the rail go ahead of a station that does not finish its first order?
@OptIn(ExperimentalCoroutinesApi::class)
private fun stuckStation() = runTest {
    var read = 0
    val orders = flow { repeat(1_000) { emit(it); read++ } }
    val shared = orders.shareIn(backgroundScope, SharingStarted.Lazily)
    backgroundScope.launch { shared.collect { awaitCancellation() } }
    runCurrent(); advanceTimeBy(1_000)
    println("  a station that stays on its first order: $read emits of the rail returned")
}

// 3. two stations with a different pace: 5 ms and 50 ms for each order, an order each 10 ms
private fun paces() = runTest {
    var read = 0
    val orders = flow { while (true) { emit(read); read++; delay(10) } }
    val shared = orders.shareIn(backgroundScope, SharingStarted.Lazily)
    var grill = 0; var desserts = 0
    backgroundScope.launch { shared.collect { delay(5); grill++ } }
    backgroundScope.launch { shared.collect { delay(50); desserts++ } }
    delay(20_000)
    println("  after 20 s: orders read=$read, grill=$grill, desserts=$desserts")
}

fun main() {
    println("== what each station has at 760 ms")
    rail("Eagerly", SharingStarted.Eagerly)
    rail("WhileSubscribed()", SharingStarted.WhileSubscribed())
    rail("bothStations", bothStations)
    println("== the slowest station sets the pace of the rail")
    stuckStation()
    paces()
}

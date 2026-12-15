package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.shareIn
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import java.util.concurrent.atomic.AtomicInteger

private val starts = AtomicInteger()
private val reads = AtomicInteger()

/** A cold flow that reads the oven thermometer each 100 ms. */
private fun thermometer(): Flow<Int> = flow {
    starts.incrementAndGet()
    var n = 0
    while (true) { reads.incrementAndGet(); emit(180 + n++); delay(100) }
}

/** Three screens collect [source] for 350 ms. The owner scope runs the shared collection. */
private suspend fun threeScreens(label: String, source: (CoroutineScope) -> Flow<Int>) {
    starts.set(0); reads.set(0)
    val owner = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    val temperature = source(owner)
    coroutineScope {
        val screens = List(3) { launch { temperature.collect { } } }
        delay(350)
        screens.forEach { it.cancel() }
    }
    owner.cancel()
    val kind = if (temperature is StateFlow) "a StateFlow" else "not a StateFlow"
    println("%-20s the flow started %d time(s) and read the oven %2d times; the result is %s".format(label, starts.get(), reads.get(), kind))
}

fun main() = runBlocking {
    threeScreens("the cold flow") { thermometer() }
    threeScreens("stateIn") { owner -> thermometer().stateIn(owner, SharingStarted.WhileSubscribed(), 0) }
    threeScreens("shareIn, replay = 1") { owner -> thermometer().shareIn(owner, SharingStarted.WhileSubscribed(), replay = 1) }
}

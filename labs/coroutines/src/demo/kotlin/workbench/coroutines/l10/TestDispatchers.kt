package workbench.coroutines.l10

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest

@OptIn(ExperimentalCoroutinesApi::class)
fun main() = runTest {
    // 1. StandardTestDispatcher, the default of runTest: launch only puts the child in the queue
    val standard = mutableListOf<String>()
    launch { standard += "child ran" }
    standard += "after launch"
    runCurrent()   // run the coroutines that wait in the queue
    println("StandardTestDispatcher:   $standard")

    // 2. UnconfinedTestDispatcher: the child starts at once, and runs to its first pause
    val unconfined = mutableListOf<String>()
    launch(UnconfinedTestDispatcher(testScheduler)) { unconfined += "child ran" }
    unconfined += "after launch"
    println("UnconfinedTestDispatcher: $unconfined")

    // 3. The reason to care: a collector of a SharedFlow with no replay gets only the values after its start
    val orders = MutableSharedFlow<String>()
    val late = mutableListOf<String>()
    val lateJob = launch { orders.collect { late += it } }
    orders.emit("soup")            // the collector is still in the queue
    runCurrent()
    println("a collector on the standard dispatcher got:   $late")
    lateJob.cancel()

    val early = mutableListOf<String>()
    val earlyJob = launch(UnconfinedTestDispatcher(testScheduler)) { orders.collect { early += it } }
    orders.emit("soup")            // the collector waits at collect
    runCurrent()
    println("a collector on the unconfined dispatcher got: $early")
    earlyJob.cancel()
}

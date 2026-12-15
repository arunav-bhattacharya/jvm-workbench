package workbench.flows.l07

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.retry
import kotlinx.coroutines.flow.shareIn
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.job
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import java.io.IOException

// Four results of one fact: shareIn and stateIn start a coroutine in the scope. Virtual time.
@OptIn(ExperimentalCoroutinesApi::class)
private fun TestScope.house(onFailure: (Throwable) -> Unit = {}) = CoroutineScope(
    SupervisorJob() + StandardTestDispatcher(testScheduler) + CoroutineExceptionHandler { _, e -> onFailure(e) })

// A board that people only glance at with .value. Nobody collects it.
@OptIn(ExperimentalCoroutinesApi::class)
private fun readOnly() = runTest {
    println("== A: a hall board that people only read with .value")
    for (started in listOf(SharingStarted.WhileSubscribed(5_000), SharingStarted.Lazily, SharingStarted.Eagerly)) {
        var fetches = 0
        val feed = flow { while (true) { fetches++; emit(176 + fetches); delay(1_000) } }
        val scope = house()
        val board: StateFlow<Int?> = feed.stateIn(scope, started, initialValue = null)
        delay(3_500)
        println("  $started: three glances read ${List(3) { board.value }}, upstream fetches=$fetches")
        scope.cancel()
    }
}

// The thermometer fails after two readings. Who hears it?
@OptIn(ExperimentalCoroutinesApi::class)
private fun upstreamFails(withRetry: Boolean) = runTest {
    println("== B: the upstream throws after two readings" + if (withRetry) ", with retry above shareIn" else "")
    val scope = house { println("  t=$currentTime: the handler of the scope got ${it::class.simpleName}: ${it.message}") }
    var runs = 0
    val thermometer: Flow<Int> = flow {
        val run = ++runs
        emit(run * 100); delay(100); emit(run * 100 + 1); delay(100)
        if (run == 1) throw IOException("thermometer lost")
    }
    val source = if (withRetry) thermometer.retry { e -> (e is IOException).also { if (it) delay(1_000) } } else thermometer
    val readings = source.shareIn(scope, SharingStarted.Eagerly, replay = 1)
    val got = mutableListOf<Int>()
    val screen = scope.launch { readings.collect { got += it } }
    delay(3_000)
    println("  t=$currentTime: the screen got $got and is still collecting: ${screen.isActive}")
    scope.cancel()
}

// A function that shares again for each call: each call leaves a coroutine in the scope.
@OptIn(ExperimentalCoroutinesApi::class)
private fun sharedPerCall() = runTest {
    println("== C: 50 calls that each take one reading")
    for (oneField in listOf(false, true)) {
        val scope = house()
        var reads = 0
        val thermometer = flow { while (true) { reads++; emit(180); delay(1_000) } }
        val field by lazy { thermometer.shareIn(scope, SharingStarted.Eagerly, replay = 1) }
        fun readings(): SharedFlow<Int> = if (oneField) field else thermometer.shareIn(scope, SharingStarted.Eagerly, replay = 1)
        repeat(50) { readings().first() }
        delay(9_500)
        val label = if (oneField) "shared one time, in a field" else "shareIn in the function"
        println("  $label: coroutines in the scope=${scope.coroutineContext.job.children.count()}, reads=$reads")
        scope.cancel()
    }
}

// stateIn(scope) has no `started` and no initial value: it waits for the first value.
@OptIn(ExperimentalCoroutinesApi::class)
private fun firstValue() = runTest {
    println("== D: the suspending stateIn(scope)")
    val scope = house()
    val settings = flow { delay(300); emit("oven at 180") }.stateIn(scope)
    println("  t=$currentTime: stateIn returned, value = ${settings.value}")
    scope.cancel()
}

fun main() {
    readOnly()
    upstreamFails(withRetry = false)
    upstreamFails(withRetry = true)
    sharedPerCall()
    firstValue()
}

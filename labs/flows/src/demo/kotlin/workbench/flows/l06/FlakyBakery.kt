@file:OptIn(FlowPreview::class)

package workbench.flows.l06

import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.emitAll
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.retryWhen
import kotlinx.coroutines.flow.single
import kotlinx.coroutines.flow.timeout
import kotlinx.coroutines.test.TestCoroutineScheduler
import kotlinx.coroutines.test.runTest
import java.io.IOException
import kotlin.time.Duration
import kotlin.time.Duration.Companion.milliseconds
import kotlin.time.Duration.Companion.seconds

@OptIn(kotlinx.coroutines.ExperimentalCoroutinesApi::class)
private suspend fun now() = currentCoroutineContext()[TestCoroutineScheduler]!!.currentTime
private suspend fun log(msg: String) = println("%5d ms  %s".format(now(), msg))

/** script(n) says what call n does: a latency in ms, or an exception thrown after 20 ms. */
private class Bakery(val name: String, val script: (Int) -> Any) {
    var calls = 0
    fun order(kind: String): Flow<String> = flow {
        val n = ++calls
        log("    $name call $n starts")
        when (val step = script(n)) {
            is Long -> { delay(step); emit("$kind from $name") }
            is Throwable -> { delay(20); throw step }
        }
    }
}

private fun transient(e: Throwable) = e is IOException || e is TimeoutCancellationException

private fun <T> Flow<T>.backoff(max: Long = 3, first: Duration = 100.milliseconds): Flow<T> = retryWhen { cause, attempt ->
    if (attempt >= max || !transient(cause)) return@retryWhen false
    val wait = first * (1L shl attempt.toInt()).toDouble()
    log("    retry ${attempt + 1} after ${cause::class.simpleName}, waiting $wait")
    delay(wait)
    true
}

private fun case(title: String, bakery: Bakery, backup: Bakery, budget: Duration? = null) = runTest {
    println("== $title")
    var f = bakery.order("sourdough").timeout(300.milliseconds).backoff()
    if (budget != null) f = f.timeout(budget)
    val loaf = f.catch { e ->
        if (!transient(e)) throw e
        log("    the corner bakery gave up (${e::class.simpleName}: ${e.message}); calling the backup")
        emitAll(backup.order("sourdough"))
    }
    val outcome = runCatching { loaf.single() }.fold({ "result: $it" }, { "caller saw ${it::class.simpleName}: ${it.message}" })
    log("  $outcome  (corner calls ${bakery.calls}, backup calls ${backup.calls})")
}

fun main() {
    case("A: two dropped calls, then a 50 ms answer", Bakery("corner") { n -> if (n <= 2) IOException("line dropped") else 50L }, Bakery("backup") { 30L })
    case("B: the corner bakery always takes 1000 ms", Bakery("corner") { 1_000L }, Bakery("backup") { 30L })
    case("C: a bread nobody bakes is not transient", Bakery("corner") { IllegalArgumentException("nobody bakes moon bread") }, Bakery("backup") { 30L })
    case("D: both bakeries closed", Bakery("corner") { IOException("corner bakery closed") }, Bakery("backup") { IOException("backup bakery closed") })
    case("E: B again, with timeout(1s) as an overall budget", Bakery("corner") { 1_000L }, Bakery("backup") { 30L }, budget = 1.seconds)

    println("== the timer runs only while the operator waits for the upstream")
    val two = flow { emit("roll 1"); delay(50); emit("roll 2") }
    runTest {
        two.timeout(100.milliseconds).collect { log("  got $it"); delay(300) }
        log("  done: the collector took 300 ms for each roll, the limit was 100 ms")
    }
    runTest {
        val e = runCatching { flow { delay(150); emit("roll 1") }.timeout(100.milliseconds).collect { } }.exceptionOrNull()!!
        log("  a first roll after 150 ms: ${e::class.simpleName}: ${e.message}")
    }
}

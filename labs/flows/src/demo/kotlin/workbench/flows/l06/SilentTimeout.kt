@file:OptIn(FlowPreview::class)

package workbench.flows.l06

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.FlowPreview
import kotlinx.coroutines.Job
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.timeout
import kotlinx.coroutines.isActive
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withTimeout
import java.io.IOException
import kotlin.time.Duration.Companion.milliseconds

private class BakeryTimeout(cause: Throwable) : Exception("the bakery timed out", cause)

// A background job that refreshes the bread board: the bakery needs 200 ms, the limit is 50 ms.
private fun breadUpdates(): Flow<String> = flow { delay(200); emit("fresh loaf") }.timeout(50.milliseconds)

/** Starts [updates] in a scope with an exception handler, waits for the job, and prints what is left. */
private fun refresher(title: String, updates: Flow<String>) = runTest {
    println("== $title")
    var heard = "nothing"
    val handler = CoroutineExceptionHandler { _, e -> heard = "${e::class.simpleName}: ${e.message}, cause ${e.cause?.let { it::class.simpleName }}" }
    val scope = CoroutineScope(Job() + handler + StandardTestDispatcher(testScheduler))
    val job = updates.launchIn(scope)
    job.join()
    println("  handler heard: $heard")
    println("  job cancelled=${job.isCancelled}, scope active=${scope.isActive}")
}

fun main() {
    refresher("a timeout leaves launchIn", breadUpdates())
    refresher("an IOException leaves launchIn", flow { delay(20); throw IOException("line dropped") })
    refresher("the timeout, translated in catch", breadUpdates().catch { e ->
        if (e is TimeoutCancellationException) throw BakeryTimeout(e) else throw e
    })

    println("== the message of withTimeout in runTest")
    runTest {
        val e = runCatching { withTimeout(50) { delay(100) } }.exceptionOrNull()!!
        println("  ${e::class.simpleName}: ${e.message}")
    }
}

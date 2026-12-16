package workbench.quotes.l03

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.delay
import kotlinx.coroutines.job
import kotlinx.coroutines.joinAll
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

@OptIn(ExperimentalCoroutinesApi::class)
private suspend fun TestScope.stop(name: String, how: suspend (CoroutineScope) -> Unit) {
    val scope = CoroutineScope(StandardTestDispatcher(testScheduler) + SupervisorJob())   // the scope of the service
    var answered = 0
    for (ms in listOf(100L, 300L, 2_000L)) {                                 // three requests in flight
        scope.launch {
            try {
                delay(ms)
                answered++
            } finally {
                withContext(NonCancellable) { delay(20) }                    // give the connection of the courier back
            }
        }
    }
    runCurrent()
    val t0 = currentTime
    how(scope)
    println("%-21s returns after %3d ms   answered: %d of 3   coroutines that still run: %d".format(
        name, currentTime - t0, answered, scope.coroutineContext.job.children.count()))
    advanceUntilIdle()
}

/** Three requests of 100, 300 and 2,000 ms are in flight. Stop the service in three ways. Virtual time. */
fun main() = runTest {
    stop("cancel()") { it.cancel() }
    stop("cancelAndJoin()") { it.coroutineContext.job.cancelAndJoin() }
    stop("500 ms, then the same") { scope ->
        val job = scope.coroutineContext.job
        withTimeoutOrNull(500) { job.children.toList().joinAll() }          // the grace period
        job.cancelAndJoin()
    }
}

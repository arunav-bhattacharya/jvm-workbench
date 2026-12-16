package workbench.quotes.l02

import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.future.future
import java.util.concurrent.CompletableFuture

private fun state(f: CompletableFuture<String>): String =
    runCatching { f.get() }.fold({ "ok" }, { if (f.isCancelled) "cancelled" else "failed: ${it.cause?.message}" })

private fun attempt(name: String, parent: Job) {
    val scope = CoroutineScope(Dispatchers.Default + parent)               // the scope of the service
    val started = CompletableDeferred<Unit>()
    val others = List(40) { scope.future { delay(200); "12.41" } }          // 40 requests wait for a price
    val failing = scope.future<String> { started.await(); throw IllegalStateException("no quote for ATHENS") }
    started.complete(Unit)
    println("$name:")
    println("  the request that failed: ${state(failing)}")
    println("  the 40 other requests:   ${others.map(::state).groupingBy { it }.eachCount()}")
    println("  a request after that:    ${state(scope.future { "12.41" })}")
    scope.cancel()
}

/** One request of 41 fails. What happens to the others, with a plain Job and with a SupervisorJob in the scope? */
fun main() {
    attempt("Job", Job())
    attempt("SupervisorJob", SupervisorJob())
}

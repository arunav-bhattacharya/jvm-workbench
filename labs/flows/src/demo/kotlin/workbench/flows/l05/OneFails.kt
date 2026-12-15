@file:OptIn(ExperimentalCoroutinesApi::class)

package workbench.flows.l05

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.asFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.flatMapMerge
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.merge
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.test.TestCoroutineScheduler
import kotlinx.coroutines.test.runTest

private suspend fun now() = currentCoroutineContext()[TestCoroutineScheduler]!!.currentTime
private suspend fun log(msg: String) = println("%5d ms  %s".format(now(), msg))

// Two doors of the kitchen. An order from a table comes each 100 ms, and an order by phone comes each 70 ms.
// With lineDownAt = 2, the phone line fails where its third order is due, at 210 ms.
private fun table(): Flow<String> = flow { for (i in 0..2) { delay(100); emit("table-$i") } }
private fun phone(lineDownAt: Int = -1): Flow<String> = flow {
    for (i in 0..3) {
        delay(70)
        if (i == lineDownAt) throw IllegalStateException("the phone line is down")
        emit("phone-$i")
    }
}

private fun <T> Flow<T>.sayEnd(name: String): Flow<T> =
    onCompletion { cause -> log("  $name ended: ${if (cause == null) "complete" else cause::class.simpleName + ": " + cause.message}") }

private fun scenario(title: String, orders: () -> Flow<String>) = runTest {
    println("== $title")
    try {
        orders().collect { log("    kitchen got $it") }
        log("done")
    } catch (e: IllegalStateException) {
        log("the caller caught ${e::class.simpleName}: ${e.message}")
    }
}

fun main() {
    scenario("merge(table, phone): each order when it comes") { merge(table(), phone()) }
    scenario("merge, and the phone line fails at 210 ms") {
        merge(table().sayEnd("table"), phone(lineDownAt = 2))
    }
    scenario("combine, and the phone line fails at 210 ms") {
        combine(table().sayEnd("table"), phone(lineDownAt = 2)) { t, p -> "$t with $p" }
    }
    scenario("flatMapMerge, and the inner flow of the phone fails at 210 ms") {
        listOf("table", "phone").asFlow().flatMapMerge { door ->
            if (door == "table") table().sayEnd("table") else phone(lineDownAt = 2)
        }
    }
}

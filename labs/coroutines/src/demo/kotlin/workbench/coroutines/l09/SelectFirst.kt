package workbench.coroutines.l09

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.selects.onTimeout
import kotlinx.coroutines.selects.select
import kotlinx.coroutines.selects.selectUnbiased

private var t0 = 0L
private fun ms() = (System.nanoTime() - t0) / 1_000_000

/** One phone call to a bakery. It prints a line when a cancel ends the call. */
private suspend fun ask(bakery: String, answerMs: Long, answer: String): String =
    try { delay(answerMs); "$bakery: $answer" }
    catch (e: CancellationException) { println("  the call to the $bakery ended with a cancel after ${ms()} ms"); throw e }

@OptIn(ExperimentalCoroutinesApi::class) // onTimeout is experimental
fun main(args: Array<String>) = runBlocking {
    val budgetMs = args.firstOrNull()?.toLong() ?: 500
    repeat(2) { round -> // round 1 includes the start of the library; round 2 does not
        t0 = System.nanoTime()
        val answer = coroutineScope {
            val corner = async { ask("corner bakery", 300, "one rye loaf left") }
            val market = async { ask("market bakery", 120, "plenty of sourdough") }
            val result = select {
                corner.onAwait { it }
                market.onAwait { it }
                onTimeout(budgetMs) { "nobody answered within $budgetMs ms: we bake our own bread" }
            }
            corner.cancel(); market.cancel() // hang up on the others
            result
        }
        println("round ${round + 1}, after ${ms()} ms: $answer")
    }

    // Two clauses that are ready at the same time: which one does select take?
    val first = CompletableDeferred("first")
    val second = CompletableDeferred("second")
    var biased = 0
    var unbiased = 0
    repeat(1_000) {
        if (select<String> { first.onAwait { it }; second.onAwait { it } } == "first") biased++
        if (selectUnbiased<String> { first.onAwait { it }; second.onAwait { it } } == "first") unbiased++
    }
    println("two ready clauses, 1000 rounds: select took the first clause $biased times, selectUnbiased $unbiased times")
}

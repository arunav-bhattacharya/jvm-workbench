package workbench.coroutines.l09

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.channels.produce
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.joinAll
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeoutOrNull
import java.io.IOException

/**
 * Three helpers cook six dishes of 100 ms each, and bring the plates to one table.
 * [closer] says who closes the table channel: "joinAll" (correct), "early", "never", or "fails" (one dish throws).
 */
@OptIn(ExperimentalCoroutinesApi::class) // produce is experimental
private suspend fun dinner(closer: String) {
    val t0 = System.nanoTime()
    fun ms() = (System.nanoTime() - t0) / 1_000_000
    val atTable = mutableListOf<String>()
    var cancelled = 0
    val end = try {
        withTimeoutOrNull(1_000) {
            coroutineScope {
                val hatch = produce { for (i in 1..6) send("dish-$i") }
                val table = Channel<String>()
                val team = List(3) {
                    launch {
                        try {
                            for (dish in hatch) {
                                delay(100) // cooking
                                if (closer == "fails" && dish == "dish-2") throw IOException("the oven broke")
                                table.send(dish)
                            }
                        } catch (e: CancellationException) { cancelled++; throw e }
                    }
                }
                when (closer) {
                    "joinAll", "fails" -> launch { team.joinAll(); table.close() } // correct: after the last helper
                    "early" -> table.close()                                       // wrong: the team still cooks
                }                                                                  // "never": nobody closes the table
                for (plate in table) atTable += plate
                "the loop ended after ${ms()} ms"
            }
        } ?: "the loop still waited after ${ms()} ms"
    } catch (e: Exception) {
        "${e::class.simpleName} after ${ms()} ms: ${e.message}"
    }
    println("%-8s %d plates at the table, %d helpers cancelled, %s".format(closer, atTable.size, cancelled, end))
}

fun main() = runBlocking {
    for (closer in listOf("joinAll", "early", "never", "fails")) dinner(closer)
}

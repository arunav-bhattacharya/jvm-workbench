package workbench.coroutines.l09

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.channels.produce
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.joinAll
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import java.util.concurrent.atomic.AtomicInteger
import kotlin.random.Random

private val busy = AtomicInteger()
private val peak = AtomicInteger()

/** One dish: 50 to 150 ms of work. The two counters give the largest number of dishes in progress. */
private suspend fun serve(dish: String): String {
    peak.accumulateAndGet(busy.incrementAndGet(), ::maxOf)
    delay(Random.nextLong(50, 150)) // carrying it, serving it
    busy.decrementAndGet()
    return dish
}

@OptIn(ExperimentalCoroutinesApi::class) // produce is experimental
fun main(args: Array<String>) = runBlocking {
    val mode = args.firstOrNull() ?: "4"
    val t0 = System.nanoTime()
    if (mode == "async") {
        // no team: one coroutine for each dish, and all 20 start at once
        coroutineScope { (1..20).map { i -> async { serve("dish-$i") } }.awaitAll() }
        println("async for each dish: no team")
    } else {
        val helpers = mode.toInt()
        coroutineScope {
            // 1. one cook puts 20 dishes through the hatch, one at a time
            val hatch = produce { for (i in 1..20) send("dish-$i") }
            // 2. fan-out: each dish goes to exactly one helper
            val table = Channel<String>()
            val team = List(helpers) { h ->
                launch {
                    for (dish in hatch) table.send("${serve(dish)} by helper $h")
                }
            }
            // 3. fan-in: close the table channel when every helper is done
            launch { team.joinAll(); table.close() }
            val perHelper = mutableMapOf<String, Int>()
            for (served in table) perHelper.merge(served.substringAfter("by "), 1, Int::plus)
            println("$helpers helpers: ${perHelper.toSortedMap()}")
        }
    }
    println("20 dishes took ${(System.nanoTime() - t0) / 1_000_000} ms, at most ${peak.get()} at the same time")
}

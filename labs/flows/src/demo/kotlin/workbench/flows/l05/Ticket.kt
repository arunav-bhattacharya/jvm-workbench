@file:OptIn(ExperimentalCoroutinesApi::class)

package workbench.flows.l05

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.asFlow
import kotlinx.coroutines.flow.buffer
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.flatMapMerge
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.toList
import kotlinx.coroutines.test.TestCoroutineScheduler
import kotlinx.coroutines.test.runTest

// The worked example of the lesson: one ticket on a stove with four burners.
private suspend fun now() = currentCoroutineContext()[TestCoroutineScheduler]!!.currentTime

private class BurntDish(dish: String) : Exception("burnt: $dish")

// Soup, salad and roast take 300, 100 and 200 ms. Each other dish takes 100 ms. The salad burns when `burns` has it.
private class Hob(private val burns: Set<String> = emptySet()) {
    private val ms = mapOf("soup" to 300L, "salad" to 100L, "roast" to 200L)
    var on = 0
    var most = 0
    val ends = mutableListOf<String>()
    suspend fun cook(dish: String): String {
        on++; most = maxOf(most, on)
        try {
            delay(ms[dish] ?: 100L)
            if (dish in burns) throw BurntDish(dish)
            return dish
        } catch (e: Throwable) {
            ends += "$dish: ${e::class.simpleName} at ${now()} ms"
            throw e
        } finally { on-- }
    }
}

// Step 1: the lambda builds the inner flow, and the cooking runs in the lane.
private fun cookAll(dishes: Flow<String>, hob: Hob): Flow<String> =
    dishes.flatMapMerge(concurrency = 4) { dish -> flow { emit(hob.cook(dish)) } }

// Step 2: a catch in the lane. Only the lane of the burnt dish ends, with a substitute.
private fun cookAllOrSubstitute(dishes: Flow<String>, hob: Hob): Flow<String> =
    dishes.flatMapMerge(concurrency = 4) { dish ->
        flow { emit(hob.cook(dish)) }
            .catch { e -> if (e is BurntDish) emit("bread for $dish") else throw e }
    }

// Step 3: a catch after flatMapMerge. The burnt lane cancels the other lanes first.
private fun cookAllThenCatch(dishes: Flow<String>, hob: Hob): Flow<String> =
    cookAll(dishes, hob).catch { e -> if (e is BurntDish) emit("bread basket") else throw e }

// Step 4: the plates in the order of the ticket, with n dishes at most that are started and not yet emitted.
private fun <T, R> Flow<T>.mapConcurrentOrdered(n: Int, f: suspend (T) -> R): Flow<R> = flow {
    coroutineScope {
        this@mapConcurrentOrdered
            .map { value -> async { f(value) } }   // start the dish
            .buffer(n - 2)                          // n - 2 wait, one is awaited below, and one is started above
            .collect { emit(it.await()) }           // emit in the order of the ticket
    }
}

private suspend fun timed(plates: Flow<String>): String {
    val seen = mutableListOf<String>()
    plates.collect { seen += "$it at ${now()}" }
    return seen.joinToString(", ")
}

fun main() {
    runTest {
        val hob = Hob()
        val plates = cookAll((1..10).map { "dish-$it" }.asFlow(), hob).toList()
        println("1. cookAll, ten dishes of 100 ms:   ${plates.size} plates, done at ${now()} ms, most on the burners = ${hob.most}")
    }
    val order = listOf("soup", "salad", "roast")
    runTest {
        val hob = Hob()
        println("   cookAll, soup, salad and roast:   ${timed(cookAll(order.asFlow(), hob))}")
    }
    runTest {
        val hob = Hob(burns = setOf("salad"))
        println("2. a catch in the lane:              ${timed(cookAllOrSubstitute(order.asFlow(), hob))}")
        println("   ends on the stove:                ${hob.ends}")
    }
    runTest {
        val hob = Hob(burns = setOf("salad"))
        println("3. a catch after flatMapMerge:       ${timed(cookAllThenCatch(order.asFlow(), hob))}")
        println("   ends on the stove:                ${hob.ends}")
    }
    for (n in listOf(2, 3, 4, 8)) runTest {
        val hob = Hob()
        val dishes = (1..20).map { "dish-$it" }
        val plates = dishes.asFlow().mapConcurrentOrdered(n) { hob.cook(it) }.toList()
        println("4. mapConcurrentOrdered($n), 20 dishes: done at %4d ms, most on the burners = %d, in the order of the ticket: %s"
            .format(now(), hob.most, plates == dishes))
    }
}

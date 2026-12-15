package workbench.coroutines.l04

import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import java.util.concurrent.atomic.AtomicInteger

/**
 * A slow bakery and a recipe book share Dispatchers.IO. 100 bakery calls block for 400 ms each.
 * 50 ms later, one call of the recipe book (10 ms) asks for an IO thread.
 * No argument: the bakery calls run on Dispatchers.IO. "view": they run on a view of 20 over IO.
 */
fun main(args: Array<String>) = runBlocking {
    val withView = args.firstOrNull() == "view"
    val bakery: CoroutineDispatcher =
        if (withView) Dispatchers.IO.limitedParallelism(20, "bakery") else Dispatchers.IO
    val active = AtomicInteger()
    val peak = AtomicInteger()
    val t0 = System.nanoTime()
    fun ms() = (System.nanoTime() - t0) / 1_000_000
    coroutineScope {
        repeat(100) {
            launch(bakery) {
                peak.accumulateAndGet(active.incrementAndGet(), ::maxOf)
                Thread.sleep(400)   // the bakery is slow, and its client blocks
                active.decrementAndGet()
            }
        }
        delay(50)
        val asked = ms()
        withContext(Dispatchers.IO) {
            println("the recipe book waited ${ms() - asked} ms for a thread of Dispatchers.IO")
            Thread.sleep(10)        // a short blocking database call
        }
    }
    println("bakery calls on $bakery: peak ${peak.get()} at once, all 100 done after ${ms()} ms")
}

package workbench.coroutines.l07

import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.runBlocking

/**
 * A producer of three items, and a collector that weighs each item for 100 ms.
 * The demo prints how long each emit took. With the argument "take", the collector stops after two items.
 */
fun main(args: Array<String>) = runBlocking {
    val t0 = System.nanoTime()
    fun ms() = (System.nanoTime() - t0) / 1_000_000
    var made = 0
    val fruit = flow {
        for (item in listOf("apples", "bananas", "cherries")) {
            made++
            val before = ms()
            println("%4d ms  emit $item".format(before))
            emit(item)   // returns when the collector is done with the item
            println("%4d ms  emit returned after ${ms() - before} ms".format(ms()))
        }
        println("%4d ms  the producer reached its end".format(ms()))
    }
    val flow = if (args.firstOrNull() == "take") fruit.take(2) else fruit
    flow.collect { item ->
        delay(100)       // the collector weighs the item
        println("%4d ms    collected $item".format(ms()))
    }
    println("the producer made $made of 3 items")
}

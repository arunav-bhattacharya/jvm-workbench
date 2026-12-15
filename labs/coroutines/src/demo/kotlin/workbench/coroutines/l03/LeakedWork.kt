package workbench.coroutines.l03

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.DelicateCoroutinesApi
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.GlobalScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

private var start = 0L
private fun ms() = (System.nanoTime() - start) / 1_000_000

private var boilOver = false

private suspend fun simmerStock(pot: String) {
    repeat(6) { step ->
        delay(100)
        if (boilOver && step == 2) throw IllegalStateException("the stock boiled over")
        println("  [${ms()} ms] $pot: still simmering, step $step")
    }
}

/** Leaks: the stock belongs to GlobalScope, not to the dinner that started it. */
@OptIn(DelicateCoroutinesApi::class)
suspend fun startStockLeaky(pot: String) {
    GlobalScope.launch { simmerStock(pot) }
}

/** Leaks in the same way: a new scope in a function has a new root job, and no code keeps it. */
suspend fun startStockNewScope(pot: String) {
    CoroutineScope(Dispatchers.IO).launch { simmerStock(pot) }
}

/** Structured: the stock is a child of the caller. */
suspend fun startStock(pot: String) = coroutineScope {
    launch { simmerStock(pot) }
}

/**
 * No argument: the stock starts in GlobalScope. "fixed": the stock is a child of the dinner.
 * "newscope": the stock starts in a new CoroutineScope. "fail": the stock in GlobalScope throws at step 2.
 */
@OptIn(DelicateCoroutinesApi::class)
fun main(args: Array<String>) = runBlocking {
    val mode = args.firstOrNull() ?: "leak"
    boilOver = mode == "fail"
    println("GlobalScope has a Job: ${GlobalScope.coroutineContext[Job] != null}")
    start = System.nanoTime()
    val dinner = launch {
        when (mode) {
            "fixed" -> startStock("stock pot")
            "newscope" -> startStockNewScope("stock pot")
            else -> startStockLeaky("stock pot")
        }
        delay(10_000) // the dinner goes on with other dishes
    }
    delay(250)
    dinner.cancel()
    println("[${ms()} ms] dinner cancelled (the guests called it off)")
    delay(500) // keep the JVM alive a little to see what still runs
    println("[${ms()} ms] main done")
}

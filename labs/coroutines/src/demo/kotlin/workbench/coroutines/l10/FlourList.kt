package workbench.coroutines.l10

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlin.system.measureTimeMillis

/** The recipe app: it needs 20 ms to say that one scoop of flour is 100 g. */
private suspend fun scoopInGrams(): Long {
    delay(20)
    return 100
}

/** 100 helpers, coroutines on Dispatchers.Default. Each one adds one scoop of flour to the same list. */
private suspend fun dinner(label: String, add: suspend (MutableMap<String, Long>) -> Unit) {
    val list = HashMap<String, Long>()
    val ms = measureTimeMillis {
        coroutineScope { repeat(100) { launch(Dispatchers.Default) { add(list) } } }
    }
    println("%-28s flour = %,6d g of 10,000 in %4d ms".format(label, list["flour"] ?: 0, ms))
}

fun main() = runBlocking {
    val view = Dispatchers.Default.limitedParallelism(1)
    val mutex = Mutex()

    dinner("view, lookup in the middle") { list ->
        withContext(view) {
            val before = list["flour"] ?: 0L
            val more = scoopInGrams()          // pauses: the view runs the next helper
            list["flour"] = before + more
        }
    }
    dinner("view, lookup first") { list ->
        val more = scoopInGrams()
        withContext(view) { list["flour"] = (list["flour"] ?: 0L) + more }   // no pause between read and write
    }
    dinner("Mutex, lookup in the middle") { list ->
        mutex.withLock {
            val before = list["flour"] ?: 0L
            val more = scoopInGrams()          // pauses, and keeps the lock
            list["flour"] = before + more
        }
    }
    dinner("Mutex, lookup first") { list ->
        val more = scoopInGrams()              // 100 lookups at the same time
        mutex.withLock { list["flour"] = (list["flour"] ?: 0L) + more }
    }
}

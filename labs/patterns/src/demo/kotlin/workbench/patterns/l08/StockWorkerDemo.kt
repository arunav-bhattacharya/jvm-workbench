package workbench.patterns.l08

import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

// Commands in a channel, and one worker that does them. Only the worker touches the shelves.

sealed interface QueuedCommand {
    data class Restock(val item: String, val units: Int) : QueuedCommand
    data class Sell(val item: String, val units: Int) : QueuedCommand
}

class StockWorker {
    private val queue = Channel<QueuedCommand>(capacity = 100)    // full: send() suspends
    private val shelves = sortedMapOf<String, Int>()              // only run() uses it

    suspend fun submit(c: QueuedCommand) = queue.send(c)
    fun stop() = queue.close()                                    // a channel has an end

    suspend fun run() {
        for (c in queue) {                                        // stops after the last command
            when (c) {
                is QueuedCommand.Restock -> shelves.merge(c.item, c.units, Int::plus)
                is QueuedCommand.Sell -> shelves.merge(c.item, -c.units, Int::plus)
            }
        }
        println("shelves $shelves")
    }
}

fun main() = runBlocking {
    val worker = StockWorker()
    val job = launch { worker.run() }
    worker.submit(QueuedCommand.Restock("rye bread", 12))
    worker.submit(QueuedCommand.Restock("jam", 6))
    worker.submit(QueuedCommand.Sell("rye bread", 5))
    worker.stop()
    job.join()
}

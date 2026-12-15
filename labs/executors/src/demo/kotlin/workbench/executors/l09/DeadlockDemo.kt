package workbench.executors.l09

import java.lang.management.ManagementFactory
import java.util.concurrent.Callable
import java.util.concurrent.CompletableFuture
import java.util.concurrent.CountDownLatch
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.TimeoutException

private fun fetchLines(table: String): List<String> = listOf("$table-1", "$table-2")   // fast: the speed is not the problem

private fun render(table: String, lines: List<String>) = "$table: ${lines.size} lines"

/**
 * Bill tasks on a pool, and each one waits for a fetch on the same pool.
 * Args: [hang|race|fixed|inline|twopools] [threads] [tables] [hold]. The default is hang 2 2.
 * hang: each thread gets a bill task before the first fetch starts, as on a busy night. race: no such hold.
 */
fun main(args: Array<String>) {
    val mode = args.getOrNull(0) ?: "hang"
    val threads = args.getOrNull(1)?.toInt() ?: 2
    val count = args.getOrNull(2)?.toInt() ?: 2
    val hold = args.getOrNull(3) == "hold"
    val tables = (1..count).map { "t$it" }
    val pool = Executors.newFixedThreadPool(threads, Thread.ofPlatform().name("bills-", 0).factory())
    val fetchPool = Executors.newFixedThreadPool(threads, Thread.ofPlatform().name("fetch-", 0).factory())
    val t0 = System.nanoTime()
    try {
        val bills: List<String> = when (mode) {
            "fixed" -> tables.map { t ->                                  // compose: no thread of the pool waits
                CompletableFuture.supplyAsync({ fetchLines(t) }, pool).thenApply { lines -> render(t, lines) }
            }.map { it.join() }                                           // only the caller waits
            "inline" -> tables.map { t ->                                 // one task does the fetch and the bill
                pool.submit(Callable { render(t, fetchLines(t)) })
            }.map { it.get() }
            "twopools" -> tables.map { t ->                               // a bill task waits for a task of another pool
                pool.submit(Callable { render(t, fetchPool.submit(Callable { fetchLines(t) }).get()) })
            }.map { it.get() }
            else -> {
                hang(pool, tables, minOf(threads, count), mode == "race", hold)
                return
            }
        }
        println("%s: %d bills on %d threads after %d ms, the last one is \"%s\"".format(
            mode, bills.size, threads, (System.nanoTime() - t0) / 1_000_000, bills.last()))
    } finally {
        pool.shutdownNow()                                                // interrupts each get() that still waits
        fetchPool.shutdownNow()
    }
}

private fun hang(pool: ExecutorService, tables: List<String>, threads: Int, race: Boolean, hold: Boolean) {
    val full = CountDownLatch(if (race) 0 else threads)                   // open when each thread has a bill task
    val bills = tables.map { t ->
        pool.submit(Callable {
            full.countDown()
            full.await()
            val lines = pool.submit(Callable { fetchLines(t) })           // a task in a task, on the same pool
            render(t, lines.get())                                        // waits for a task in the queue
        })
    }
    Thread.sleep(300)
    val tpe = pool as ThreadPoolExecutor
    println("after 300 ms: active=%d, queued=%d, completed=%d".format(tpe.activeCount, tpe.queue.size, tpe.completedTaskCount))
    Thread.getAllStackTraces().forEach { (thread, stack) ->
        if (thread.name == "bills-0") {
            for (frame in stack) {
                if (frame.className.endsWith("FutureTask") && frame.methodName == "get") {
                    println("bills-0 is ${thread.state} in ${frame.className}.get")
                }
            }
        }
    }
    val found = ManagementFactory.getThreadMXBean().findDeadlockedThreads()
    println("findDeadlockedThreads() finds " + if (found == null) "no deadlock" else "${found.size} threads")
    if (hold) {
        println("for 30 s, run: jcmd ${ProcessHandle.current().pid()} Thread.print")
        Thread.sleep(30_000)
    }
    try {
        println(bills.last().get(2, TimeUnit.SECONDS))
    } catch (e: TimeoutException) {
        println("after 2 s more: active=%d, queued=%d, completed=%d".format(tpe.activeCount, tpe.queue.size, tpe.completedTaskCount))
        println("no bill for the last table: each thread waits for a fetch that cannot start")
    }
}

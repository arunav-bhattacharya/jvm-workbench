package workbench.executors.l08

import java.util.concurrent.CompletableFuture
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ForkJoinPool
import java.util.concurrent.atomic.LongAdder
import java.util.stream.IntStream

private fun work(item: Int): Long {
    var h = item.toLong()
    for (i in 0 until 20_000) h = (h * 31 + i) % 1_000_003          // arithmetic only
    return h
}

/** Which threads run a parallel stream? Pass a number to set the parallelism of the common pool. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {                           // this property counts only before the first use of the pool
        System.setProperty("java.util.concurrent.ForkJoinPool.common.parallelism", args[0])
    }
    println("cores: %d, parallelism of the common pool: %d".format(
        Runtime.getRuntime().availableProcessors(), ForkJoinPool.getCommonPoolParallelism()))

    val items = ConcurrentHashMap<String, LongAdder>()             // the items that each thread did
    IntStream.range(0, 2_000).parallel().forEach { i ->
        work(i)
        items.computeIfAbsent(Thread.currentThread().name) { LongAdder() }.increment()
    }
    val onMain = items["main"]?.sum() ?: 0
    val workers = items.keys.count { it.startsWith("ForkJoinPool.commonPool-worker-") }
    println("the parallel stream ran on ${items.size} threads")
    println("  main: %,d of 2,000 items".format(onMain))
    println("  %d workers of the common pool: %,d of 2,000 items".format(workers, 2_000 - onMain))

    val name = CompletableFuture.supplyAsync { Thread.currentThread().name }.join()
    println("supplyAsync with no pool ran on $name")
}

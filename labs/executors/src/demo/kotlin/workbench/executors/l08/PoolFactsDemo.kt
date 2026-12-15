package workbench.executors.l08

import java.util.TreeSet
import java.util.concurrent.Callable
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ForkJoinPool
import java.util.concurrent.atomic.AtomicReference
import java.util.stream.IntStream

private fun work(item: Int): Long {
    var h = item.toLong()
    for (i in 0 until 20_000) h = (h * 31 + i) % 1_000_003          // arithmetic only
    return h
}

/** Four facts about ForkJoinPool, each with its proof on the screen. */
fun main() {
    // 1. a parallel stream that starts in a task of your own ForkJoinPool
    ForkJoinPool(3).use { own ->
        val threads = own.submit(Callable {
            val names = ConcurrentHashMap.newKeySet<String>()
            IntStream.range(0, 2_000).parallel().forEach { i ->
                work(i)
                names.add(Thread.currentThread().name)
            }
            names
        }).get()
        println("1. a parallel stream in a task of ForkJoinPool(3) ran on ${TreeSet(threads)}")
    }

    // 2. the common pool does not shut down
    val common = ForkJoinPool.commonPool()
    common.shutdown()
    common.shutdownNow()
    println("2. after shutdown() and shutdownNow() on the common pool: isShutdown() is ${common.isShutdown}" +
        ", and a parallel stream gives ${IntStream.range(0, 1_000).parallel().sum()}")

    // 3. the task class of a parallel stream
    val frames = AtomicReference<Array<StackTraceElement>>()
    IntStream.range(0, 2_000).parallel().forEach { i ->
        work(i)
        if (Thread.currentThread().name.startsWith("ForkJoinPool")) {
            frames.compareAndSet(null, Thread.currentThread().stackTrace)
        }
    }
    println("3. a worker in a parallel stream, its frames with a task or a pool:")
    for (frame in frames.get()) {
        val name = frame.className
        if ("Task" in name || "Completer" in name || "ForkJoin" in name) println("     $name.${frame.methodName}")
    }

    // 4. the scheduler of the virtual threads
    Thread.ofVirtual().start { println("4. a virtual thread prints itself: ${Thread.currentThread()}") }.join()
}

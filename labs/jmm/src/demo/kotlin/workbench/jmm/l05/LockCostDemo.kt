package workbench.jmm.l05

import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

private class SyncLazy {
    private var table: Any? = null

    @Synchronized
    fun get(): Any {                               // each call takes the lock
        if (table == null) table = Any()
        return table!!
    }
}

private class DoubleCheckLazy {
    @Volatile private var table: Any? = null

    fun get(): Any {
        table?.let { return it }                   // each call after the first: one volatile read
        synchronized(this) {
            table?.let { return it }
            val t = Any()
            table = t
            return t
        }
    }
}

private object TableHolder {
    @JvmField val TABLE = Any()                    // each call after the first: one read of a static final field
}

private var threads = 8
private const val CALLS = 10_000_000

/**
 * Eight threads call a lazy getter 10,000,000 times each, after the first call built the table.
 * Times three getters: a synchronized method, a double check on a volatile field, and an object as the holder.
 * An argument sets the number of threads: -Pargs=1 gives one thread.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) threads = args[0].toInt()
    val sync = SyncLazy()
    val doubleCheck = DoubleCheckLazy()
    for (run in 1..3) {
        println("run %d: synchronized method %,6d ms   volatile double check %,4d ms   holder class %,4d ms"
            .format(run, time { sync.get() }, time { doubleCheck.get() }, time { TableHolder.TABLE }))
    }
    println("each time: %d thread(s), %,d calls for each thread".format(threads, CALLS))
}

private fun time(getter: () -> Any): Long {
    val ready = CountDownLatch(threads)
    val go = CountDownLatch(1)
    val sums = LongArray(threads)
    val callers = List(threads) { id ->
        thread(name = "caller-$id") {
            ready.countDown()
            go.await()
            var sum = 0L
            for (k in 0 until CALLS) sum += getter().hashCode() and 1   // use each result
            sums[id] = sum
        }
    }
    ready.await()
    val start = System.nanoTime()
    go.countDown()
    callers.forEach { it.join() }
    return (System.nanoTime() - start) / 1_000_000
}

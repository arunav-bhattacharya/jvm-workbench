package workbench.nio.l01

import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.SynchronousQueue
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlin.math.roundToInt

/**
 * Little's law on a thread pool: requests in service = requests each second x seconds for each request.
 * A request here is only a sleep, as a thread that waits for a slow service.
 * Args: [requests each second] [ms for each request] [pool size, 0 = a new thread when no thread is free]
 * With no args, it runs three cases.
 */
fun main(args: Array<String>) {
    if (args.size == 3) {
        littlesLaw(args[0].toInt(), args[1].toInt(), args[2].toInt())
    } else {
        littlesLaw(800, 150, 0)     // a usual day
        littlesLaw(800, 630, 0)     // the slow service has a bad day
        littlesLaw(800, 630, 200)   // the bad day with a pool of 200 threads
    }
}

private fun littlesLaw(perSecond: Int, ms: Int, poolSize: Int) {
    val pool = if (poolSize == 0) ThreadPoolExecutor(0, Int.MAX_VALUE, 60, TimeUnit.SECONDS, SynchronousQueue())
    else ThreadPoolExecutor(poolSize, poolSize, 0, TimeUnit.SECONDS, LinkedBlockingQueue())
    val inService = AtomicInteger()
    val arrivals = Executors.newSingleThreadScheduledExecutor()
    arrivals.scheduleAtFixedRate({
        pool.execute {
            inService.incrementAndGet()
            try {
                Thread.sleep(ms.toLong())               // the thread waits; it does no work
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
            } finally {
                inService.decrementAndGet()
            }
        }
    }, 0, 1_000_000L / perSecond, TimeUnit.MICROSECONDS)

    val t0 = System.nanoTime()
    Thread.sleep(1_000)                                 // let the pool fill
    var sum = 0L
    val samples = 200
    repeat(samples) {                                   // 2 seconds, one sample each 10 ms
        sum += inService.get()
        Thread.sleep(10)
    }
    arrivals.shutdownNow()
    println("%d requests/s x %d ms = %d by Little's law. %s: %d in service (average), %d threads, %,d in the queue after %.1f s".format(
        perSecond, ms, perSecond * ms / 1_000,
        if (poolSize == 0) "No limit" else "Pool of $poolSize",
        (sum.toDouble() / samples).roundToInt(), pool.largestPoolSize, pool.queue.size,
        (System.nanoTime() - t0) / 1e9))
    pool.shutdownNow()
}

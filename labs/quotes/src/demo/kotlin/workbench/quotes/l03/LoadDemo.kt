package workbench.quotes.l03

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withTimeoutOrNull
import java.util.concurrent.ConcurrentLinkedQueue
import java.util.concurrent.atomic.AtomicInteger

private const val SECONDS = 5

private fun ms(since: Long) = (System.nanoTime() - since) / 1_000_000

private suspend fun load(perSecond: Int, maxInFlight: Int?) {
    val courier = Semaphore(10)                                      // 10 calls at a time, 50 ms each: 200 a second
    val door = maxInFlight?.let { Semaphore(it) }
    val live = ConcurrentLinkedQueue<Long>()                         // the time of each live answer
    val late = AtomicInteger()
    val busy = AtomicInteger()
    val begin = System.nanoTime()
    coroutineScope {
        repeat(perSecond * SECONDS) { i ->
            val wait = i * 1_000L / perSecond - ms(begin)             // a steady stream: it does not wait for answers
            if (wait > 0) delay(wait)
            launch {
                val start = System.nanoTime()
                if (door != null && !door.tryAcquire()) { busy.incrementAndGet(); return@launch }
                try {
                    val price = withTimeoutOrNull(300) { courier.withPermit { delay(50); "12.41" } }
                    if (price != null) live += ms(start) else late.incrementAndGet()
                } finally {
                    door?.release()
                }
            }
        }
    }
    val times = live.sorted()
    println("%-9s  live: %4d (%3d a second)   late: %4d   busy: %4d   live answers: p50 %3d ms, p99 %3d ms".format(
        if (maxInFlight == null) "no door" else "door $maxInFlight", times.size, times.size / SECONDS, late.get(), busy.get(),
        times[times.size / 2], times[times.size * 99 / 100]))
}

/**
 * A load test in real time: a steady stream of requests for 5 seconds, to a service that can answer 200 a second.
 * The argument is the number of requests a second (400 with no argument).
 */
fun main(args: Array<String>) = runBlocking(Dispatchers.Default) {
    val perSecond = args.firstOrNull()?.toInt() ?: 400
    load(200, null)                                                  // the first run only warms up the JVM
    println("$perSecond requests a second for $SECONDS s, deadline 300 ms:")
    for (maxInFlight in listOf(null, 50, 20)) load(perSecond, maxInFlight)
}

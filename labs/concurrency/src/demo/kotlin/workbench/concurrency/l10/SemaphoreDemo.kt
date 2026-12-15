package workbench.concurrency.l10

import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// 20 threads each make one call of 120 ms to the bank. A Semaphore limits the calls that run at the same time.
//   no argument:   5 permits
//   -Pargs=20:     20 permits, so no call waits
private inline fun <T> Semaphore.withPermit(block: () -> T): T {
    acquire()                                                          // before the try
    try {
        return block()
    } finally {
        release()
    }
}

fun main(args: Array<String>) {
    val permits = args.firstOrNull()?.toInt() ?: 5
    val bank = Semaphore(permits)
    val inFlight = AtomicInteger()
    val peak = AtomicInteger()
    val t0 = System.nanoTime()
    val requests = List(20) {
        thread {
            bank.withPermit {
                peak.accumulateAndGet(inFlight.incrementAndGet(), Math::max)
                Thread.sleep(120)                                      // the call to the bank
                inFlight.decrementAndGet()
            }
        }
    }
    requests.forEach { it.join() }
    println("$permits permits: 20 calls, most calls at one time ${peak.get()}, took ${(System.nanoTime() - t0) / 1_000_000} ms")
}

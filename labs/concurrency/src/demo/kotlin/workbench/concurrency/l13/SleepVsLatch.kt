package workbench.concurrency.l13

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

// A test checks that a background worker recorded a refund. One version sleeps 3 ms and then looks;
// the other version waits on a latch. Each version runs 100 times while one busy thread for each core
// keeps the computer busy, as on a build server. -Pargs=10 changes the sleep to 10 ms.
@Volatile private var burn = true

// the code under test: records the refund on a second thread, about 2 ms of work
private fun recordAsync(whenDone: () -> Unit): Thread = thread {
    val end = System.nanoTime() + 2_000_000
    while (System.nanoTime() < end) Thread.onSpinWait()
    whenDone()
}

fun main(args: Array<String>) {
    val sleepMs = args.firstOrNull()?.toLong() ?: 3L
    val cores = Runtime.getRuntime().availableProcessors()
    repeat(cores) { thread(isDaemon = true) { while (burn) Thread.onSpinWait() } }   // a busy computer
    var sleepFailed = 0
    var latchFailed = 0
    val t0 = System.nanoTime()
    repeat(100) {
        var recorded = false
        val t = recordAsync { recorded = true }
        Thread.sleep(sleepMs)                              // a guess
        if (!recorded) sleepFailed++                       // the test looks too early
        t.join()
    }
    val t1 = System.nanoTime()
    repeat(100) {
        val recorded = CountDownLatch(1)
        recordAsync { recorded.countDown() }
        if (!recorded.await(5, TimeUnit.SECONDS)) latchFailed++   // waits for the event, 5 s at most
    }
    val t2 = System.nanoTime()
    burn = false
    println("busy threads: $cores")
    println("sleep(%d ms), then assert: failed %d of 100, in %,d ms".format(sleepMs, sleepFailed, (t1 - t0) / 1_000_000))
    println("latch.await(5 s):         failed %d of 100, in %,d ms".format(latchFailed, (t2 - t1) / 1_000_000))
}

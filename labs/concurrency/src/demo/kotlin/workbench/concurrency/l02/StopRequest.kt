package workbench.concurrency.l02

import kotlin.concurrent.thread

@Volatile private var sink = 0L

private fun batch() {                                                // a short piece of busy work
    var sum = 0L
    for (i in 0 until 100_000) sum += (i * 31L) % 7
    sink = sum
}

// interrupt() wakes a thread that sleeps. A busy thread gets only the flag, and must look at it.
fun main() {
    val t0 = System.nanoTime()
    fun ms() = (System.nanoTime() - t0) / 1_000_000
    val sleeper = thread(name = "sleeper") {
        try {
            Thread.sleep(10_000)
            println("%5d ms  sleeper: slept the full 10 seconds".format(ms()))
        } catch (e: InterruptedException) {
            println("%5d ms  sleeper: sleep() threw InterruptedException".format(ms()))
        }
    }
    val looks = thread(name = "looks") {
        var batches = 0L
        while (!Thread.currentThread().isInterrupted) {              // looks at the flag after each batch
            batch()
            batches++
        }
        println("%5d ms  looks:   saw the flag after %,d batches, and stopped".format(ms(), batches))
    }
    val deaf = thread(name = "deaf") {
        var done = 0
        while (done < 20_000) {                                      // never sleeps, never looks at the flag
            batch()
            done++
        }
        println("%5d ms  deaf:    ended after %,d of 20,000 batches, flag is %b".format(ms(), done, Thread.currentThread().isInterrupted))
    }

    Thread.sleep(200)
    println("%5d ms  main:    interrupt() on the three threads".format(ms()))
    sleeper.interrupt(); looks.interrupt(); deaf.interrupt()
    sleeper.join(); looks.join(); deaf.join()
}

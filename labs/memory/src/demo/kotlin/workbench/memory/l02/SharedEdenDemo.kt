package workbench.memory.l02

import workbench.memory.Jvm
import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

private const val THREADS = 8
private const val ARRAYS = 5_000_000
private val LAST = Array(THREADS) { arrayOfNulls<Any>(64) }         // the arrays escape into this property

private fun millis(): Long {
    val go = CountDownLatch(1)
    val threads = List(THREADS) { id ->
        thread {
            val last = LAST[id]
            go.await()
            for (i in 0 until ARRAYS) last[i and 63] = ByteArray(24)   // 40 bytes each
        }
    }
    val start = System.nanoTime()
    go.countDown()
    threads.forEach { it.join() }
    return (System.nanoTime() - start) / 1_000_000
}

/**
 * Eight threads make 5,000,000 small arrays each, two times: with TLABs (the default), and with -XX:-UseTLAB,
 * where each new object takes its memory directly from the eden that all threads share.
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        val demo = "workbench.memory.l02.SharedEdenDemoKt"
        Jvm.run(listOf("-Xmx1g", "-Xms1g", "-XX:+UseG1GC"), demo, "with TLABs")
        Jvm.run(listOf("-Xmx1g", "-Xms1g", "-XX:+UseG1GC", "-XX:-UseTLAB"), demo, "with -XX:-UseTLAB")
        return
    }
    for (round in 1..3) println("%-20s round %d: %,6d ms for 40,000,000 arrays".format(args[0], round, millis()))
}

package workbench.executors.l03

import com.sun.management.OperatingSystemMXBean
import java.lang.management.ManagementFactory
import java.security.MessageDigest
import java.util.concurrent.Executors
import java.util.concurrent.atomic.LongAdder

// pure computation: a SHA-256 checksum of `blocks` blocks of 16 KB
private fun hash(blocks: Int): Long {
    val sha = MessageDigest.getInstance("SHA-256")
    val block = ByteArray(16 * 1024)
    repeat(blocks) { sha.update(block) }
    return sha.digest()[0].toLong()
}

/**
 * Tasks that compute for about 20 ms and then wait 180 ms, on pools of 1, 5, 10 and 20 threads for
 * each core. For each pool the demo prints the tasks that end in a second, the number of cores that
 * the JVM kept busy, and the average time of the compute part.
 */
fun main() {
    val cores = Runtime.getRuntime().availableProcessors()
    val os = ManagementFactory.getOperatingSystemMXBean() as OperatingSystemMXBean
    repeat(20) { hash(1_000) }                          // warm up the JIT
    val t = System.nanoTime()
    hash(3_000)
    val blocks = (3_000 * 20 / ((System.nanoTime() - t) / 1e6)).toInt()   // the blocks that take 20 ms on this machine
    println("availableProcessors() = $cores")
    println("threads     tasks/s   cores busy   compute part")
    for (threads in listOf(cores, 5 * cores, 10 * cores, 20 * cores)) {
        val tasks = threads * 10
        val compute = LongAdder()
        val cpu0 = os.processCpuTime
        val t0 = System.nanoTime()
        Executors.newFixedThreadPool(threads).use { pool ->
            repeat(tasks) {
                pool.execute {
                    val start = System.nanoTime()
                    hash(blocks)                        // the compute part: needs a core
                    compute.add(System.nanoTime() - start)
                    Thread.sleep(180)                   // the wait part: needs no core
                }
            }
        }
        val seconds = (System.nanoTime() - t0) / 1e9
        val busy = (os.processCpuTime - cpu0) / 1e9 / seconds   // CPU seconds in each second
        println("%7d %11.0f %7.1f of %d %11.0f ms".format(threads, tasks / seconds, busy, cores, compute.sum() / 1e6 / tasks))
    }
}

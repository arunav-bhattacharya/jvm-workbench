package workbench.executors.l03

import java.security.MessageDigest
import java.util.concurrent.Executors

// pure computation: a SHA-256 checksum of 16 MB, like fingerprinting a big file. No waiting, no locks.
private fun hash(seed: Long): Long {
    val sha = MessageDigest.getInstance("SHA-256")
    val block = ByteArray(16 * 1024)
    block[0] = seed.toByte()
    repeat(1_000) { sha.update(block) }
    return sha.digest()[0].toLong()
}

/** The same CPU-bound job (96 hashing tasks) on pools from 1 thread to 4 threads for each core. */
fun main() {
    val cores = Runtime.getRuntime().availableProcessors()
    println("availableProcessors() = $cores")
    repeat(20) { hash(it.toLong()) }                    // warm up the JIT
    // the pool sizes, in order and with no size twice: 1, 2, 4, the cores, 2 x cores, 4 x cores
    for (threads in sortedSetOf(1, 2, 4, cores, 2 * cores, 4 * cores)) {
        val t0 = System.nanoTime()
        val sum = Executors.newFixedThreadPool(threads).use { pool ->
            val parts = (0 until 96).map { task -> pool.submit<Long> { hash(task.toLong()) } }
            parts.sumOf { it.get() }
        }
        println("%3d threads: %,5d ms   (checksum %d)".format(threads, (System.nanoTime() - t0) / 1_000_000, sum))
    }
}

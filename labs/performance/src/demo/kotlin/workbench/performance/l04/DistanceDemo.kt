package workbench.performance.l04

import java.lang.invoke.MethodHandles
import java.lang.invoke.VarHandle
import java.nio.ByteBuffer
import java.nio.ByteOrder

// Kotlin twin of DistanceDemo.java: pairs of threads, and each thread adds 1 to its own long 25 million times.
// Only the distance between the two longs of a pair changes. The argument is the number of pairs; the default is 1.

private val LONG: VarHandle = MethodHandles.byteBufferViewVarHandle(LongArray::class.java, ByteOrder.nativeOrder())
private const val N = 25_000_000

private fun addTo(memory: ByteBuffer, offset: Int) {
    for (i in 0 until N) LONG.setVolatile(memory, offset, (LONG.getVolatile(memory, offset) as Long) + 1L)
    check((LONG.getVolatile(memory, offset) as Long) == N.toLong()) { "an update was lost" }
}

private fun millis(pairs: Int, distance: Int): Long {
    val threads = List(pairs) {
        val memory = ByteBuffer.allocateDirect(2048).alignedSlice(512)      // starts at a multiple of 512 bytes
        listOf(Thread { addTo(memory, 0) }, Thread { addTo(memory, distance) })
    }.flatten()
    val t0 = System.nanoTime()
    threads.forEach { it.start() }
    threads.forEach { it.join() }
    return (System.nanoTime() - t0) / 1_000_000
}

fun main(args: Array<String>) {
    val pairs = args.firstOrNull()?.toInt() ?: 1
    millis(pairs, 512)                                                      // warm-up, with no line in common
    for (distance in listOf(8, 32, 64, 120, 128, 256)) {
        val ms = List(5) { millis(pairs, distance) }.sorted()
        println("%3d bytes apart: %5d ms   (lowest %d, highest %d)".format(distance, ms[2], ms[0], ms[4]))
    }
}

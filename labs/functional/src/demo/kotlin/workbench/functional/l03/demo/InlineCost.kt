package workbench.functional.l03.demo

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

var lastNanos = 0L

/** Not inline: the lambda becomes an object, and a `var` that it changes goes into a Ref box. */
fun <T> measured(block: () -> T): T {
    val start = System.nanoTime()
    val result = block()
    lastNanos = System.nanoTime() - start
    return result
}

/** Inline: the compiler copies this body, and the body of the lambda, into each caller. */
inline fun <T> measuredInline(block: () -> T): T {
    val start = System.nanoTime()
    val result = block()
    lastNanos = System.nanoTime() - start
    return result
}

fun totalWithLambda(a: Long, b: Long): Long {
    var total = 0L
    measured { total += a; total += b }
    return total
}

fun totalInlined(a: Long, b: Long): Long {
    var total = 0L
    measuredInline { total += a; total += b }
    return total
}

/** The bytes that this thread allocates in 1,000 calls of `f`. */
val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean
inline fun bytesFor1000(f: () -> Unit): Long {
    val before = threads.currentThreadAllocatedBytes
    for (i in 1..1_000) f()
    return threads.currentThreadAllocatedBytes - before
}

fun main() {
    // One call of each before the measurement, so that the classes are loaded.
    println("totals: ${totalWithLambda(500, 250)} and ${totalInlined(500, 250)}")
    bytesFor1000 { }
    println("with a lambda object: ${bytesFor1000 { totalWithLambda(500, 250) } / 1_000} bytes for each call")
    println("inline:               ${bytesFor1000 { totalInlined(500, 250) } / 1_000} bytes for each call")
    repeat(5_000) { bytesFor1000 { totalWithLambda(500, 250) } }     // now the JIT compiler knows the code
    println("with a lambda object, after 5,000,000 calls: ${bytesFor1000 { totalWithLambda(500, 250) } / 1_000} bytes for each call")
}

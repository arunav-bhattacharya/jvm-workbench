package workbench.kotlin.l01.demo

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

/** Adds one number for each job. The compiler pastes this loop, and the lambda, into each caller. */
inline fun sumInline(jobs: Int, perJob: (Long) -> Long): Long {
    var total = 0L
    for (job in 1L..jobs) total += perJob(job * 1_000)
    return total
}

/** The same loop without inline: each job is one call of perJob.invoke, with a Long in and a Long out. */
fun sumPlain(jobs: Int, perJob: (Long) -> Long): Long {
    var total = 0L
    for (job in 1L..jobs) total += perJob(job * 1_000)
    return total
}

fun oneInline(jobs: Int): Long = sumInline(jobs) { pages -> pages * 3 / 100 }

fun onePlain(jobs: Int): Long = sumPlain(jobs) { pages -> pages * 3 / 100 }

/** Four different lambdas, one after the other, through the same helper. */
fun fourInline(jobs: Int): Long =
    sumInline(jobs / 4) { it * 3 / 100 } + sumInline(jobs / 4) { it * 5 } + sumInline(jobs / 4) { it / 500 } + sumInline(jobs / 4) { it + 12 }

fun fourPlain(jobs: Int): Long =
    sumPlain(jobs / 4) { it * 3 / 100 } + sumPlain(jobs / 4) { it * 5 } + sumPlain(jobs / 4) { it / 500 } + sumPlain(jobs / 4) { it + 12 }

private const val MILLION = 1_000_000
private val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean

/** Prints the bytes of new objects and the nanoseconds for each job. */
fun report(name: String, jobs: Int, work: (Int) -> Long) {
    val bytes = threads.currentThreadAllocatedBytes
    val start = System.nanoTime()
    work(jobs)
    val ns = System.nanoTime() - start
    println("%-34s %3.0f bytes %6.1f ns".format(name, (threads.currentThreadAllocatedBytes - bytes) / jobs.toDouble(), ns / jobs.toDouble()))
}

fun main() {
    oneInline(1); onePlain(1); fourPlain(4)                  // load each class and each lambda first
    println("for each job:")
    report("not inline, first 2,000 jobs", 2_000, ::onePlain)
    repeat(50) { oneInline(MILLION); onePlain(MILLION) }     // the JIT compiler has time to work now
    report("inline, one lambda", 20 * MILLION, ::oneInline)
    report("not inline, one lambda", 20 * MILLION, ::onePlain)
    repeat(50) { fourInline(MILLION); fourPlain(MILLION) }
    report("inline, four lambdas", 20 * MILLION, ::fourInline)
    report("not inline, four lambdas", 20 * MILLION, ::fourPlain)
}

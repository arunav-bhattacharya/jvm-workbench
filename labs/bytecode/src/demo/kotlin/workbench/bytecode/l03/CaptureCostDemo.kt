package workbench.bytecode.l03

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

// Evaluates each lambda line 1,000,000 times and counts the memory that this thread asked for.
object CaptureCost {
    const val TIMES = 1_000_000
    @Volatile var keep: Any? = null                                // a shared place, so the JIT cannot remove the object

    fun plusFive(): (Int) -> Int = { s -> s + 5 }                  // captures nothing
    fun delay(extra: Int): (Int) -> Int = { s -> s + extra }       // captures one Int
}

fun main() {
    val memory = ManagementFactory.getThreadMXBean() as ThreadMXBean
    for (i in 0 until 10) CaptureCost.keep = if (i % 2 == 0) CaptureCost.plusFive() else CaptureCost.delay(i)

    val a = memory.currentThreadAllocatedBytes
    for (i in 0 until CaptureCost.TIMES) CaptureCost.keep = CaptureCost.plusFive()
    val b = memory.currentThreadAllocatedBytes
    for (i in 0 until CaptureCost.TIMES) CaptureCost.keep = CaptureCost.delay(i)
    val c = memory.currentThreadAllocatedBytes

    println("captures nothing:  ${(b - a) / CaptureCost.TIMES} bytes for each evaluation")
    println("captures an Int:   ${(c - b) / CaptureCost.TIMES} bytes for each evaluation")
}

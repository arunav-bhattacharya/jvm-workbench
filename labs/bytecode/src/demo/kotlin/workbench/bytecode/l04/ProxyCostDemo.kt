package workbench.bytecode.l04

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory
import java.lang.reflect.InvocationHandler
import java.lang.reflect.Proxy

interface KSeats { fun add(a: Int, b: Int): Int }
interface KProps { fun count(): Int }
class RealKSeats : KSeats { override fun add(a: Int, b: Int) = a + b }

private const val CALLS = 20_000_000
private val memory = ManagementFactory.getThreadMXBean() as ThreadMXBean
private val ADD = KSeats::class.java.getMethod("add", Int::class.java, Int::class.java)   // as in a generated class
private var sum = 0                                                  // the results go here, so the JIT keeps the calls

/** Runs the work five times, and prints the fastest run. */
private inline fun measure(name: String, work: (Int) -> Int) {
    var best = Double.MAX_VALUE
    var bytes = 0.0
    repeat(5) {
        val before = memory.currentThreadAllocatedBytes
        val start = System.nanoTime()
        var s = 0
        for (i in 0 until CALLS) s += work(i)
        best = minOf(best, (System.nanoTime() - start) / CALLS.toDouble())
        bytes = (memory.currentThreadAllocatedBytes - before) / CALLS.toDouble()
        sum += s
    }
    println("%-22s %5.1f ns, %3.0f bytes for each call".format(name, best, bytes))
}

/** The price of the class, and the price of each call. A rough measure: JMH is the correct tool. */
fun main() {
    val real: KSeats = RealKSeats()
    val h = InvocationHandler { _, m, a -> m.invoke(real, *a) }
    val loader = KSeats::class.java.classLoader
    for (type in listOf(KSeats::class.java, KSeats::class.java, KProps::class.java, KProps::class.java)) {
        val start = System.nanoTime()
        val p = Proxy.newProxyInstance(loader, arrayOf(type), h)
        println("%s: %,d microseconds, %s".format(type.simpleName, (System.nanoTime() - start) / 1000, p.javaClass.name))
    }
    val proxy = Proxy.newProxyInstance(loader, arrayOf(KSeats::class.java), h) as KSeats
    val local = ADD
    measure("direct call") { real.add(it, 4) }
    measure("proxy") { proxy.add(it, 4) }
    measure("invoke, static final") { ADD.invoke(real, it, 4) as Int }
    measure("invoke, local variable") { local.invoke(real, it, 4) as Int }
}

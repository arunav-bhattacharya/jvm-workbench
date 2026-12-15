package workbench.jmm.l06

import java.lang.invoke.MethodHandles
import java.lang.invoke.VarHandle

private class CostSlot {
    @JvmField var value = 0L

    companion object {
        val VALUE: VarHandle = MethodHandles.lookup().findVarHandle(CostSlot::class.java, "value", Long::class.javaPrimitiveType)
    }
}

private val VALUE = CostSlot.VALUE

private const val WRITES = 100_000_000

/*
 * One thread writes one field 100,000,000 times in each of three access modes, and the demo times each mode.
 * A loop this small gives a rough number. Read the later runs: the first run includes the work of the JIT compiler.
 */
fun main() {
    val slot = CostSlot()
    for (run in 1..5) {
        val t0 = System.nanoTime()
        for (i in 0 until WRITES) VALUE.setOpaque(slot, i.toLong())
        val t1 = System.nanoTime()
        for (i in 0 until WRITES) VALUE.setRelease(slot, i.toLong())
        val t2 = System.nanoTime()
        for (i in 0 until WRITES) VALUE.setVolatile(slot, i.toLong())
        val t3 = System.nanoTime()
        println("run %d: setOpaque %,4d ms   setRelease %,4d ms   setVolatile %,4d ms"
            .format(run, (t1 - t0) / 1_000_000, (t2 - t1) / 1_000_000, (t3 - t2) / 1_000_000))
    }
    println("each time: %,d writes of one field by one thread (last value %,d)".format(WRITES, slot.value))
}

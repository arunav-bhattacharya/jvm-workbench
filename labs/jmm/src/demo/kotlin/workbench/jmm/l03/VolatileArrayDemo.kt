package workbench.jmm.l03

import java.util.concurrent.atomic.AtomicIntegerArray
import kotlin.concurrent.thread

@Volatile private var open = BooleanArray(4)        // a volatile reference, plain elements
private val openAtomic = AtomicIntegerArray(4)      // each element acts as a volatile field

/** A volatile field holds an array with one element for each gate. Is a write to an element visible to a thread that waits? */
fun main(args: Array<String>) {
    val atomic = args.firstOrNull() == "atomic"
    // daemon, so the JVM can exit even if the gate thread never stops
    val gate = thread(isDaemon = true) {
        if (atomic) waitOnAtomicElement() else waitOnPlainElement()
    }

    Thread.sleep(1_000)     // give the JIT time to compile the loop
    open[0] = true          // a write to an element: not a volatile write
    openAtomic.set(0, 1)    // a volatile write to an element
    println("main opened gate 0")

    gate.join(3_000)
    println("gate thread still waiting 3 s later? ${gate.isAlive}")
}

private fun waitOnPlainElement() {
    val gates = open             // one volatile read of the reference
    var spins = 0L
    while (!gates[0]) spins++    // plain reads of the element
    println("gate thread (plain element) saw gate 0 open after %,d spins".format(spins))
}

private fun waitOnAtomicElement() {
    var spins = 0L
    while (openAtomic.get(0) == 0) spins++   // a volatile read of the element in each pass
    println("gate thread (AtomicIntegerArray) saw gate 0 open after %,d spins".format(spins))
}

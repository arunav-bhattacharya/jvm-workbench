package workbench.patterns.l08

import java.util.concurrent.CopyOnWriteArrayList

// A listener that nobody removes: it keeps its owner in memory, and it runs for each order.

private class VisitBus {
    private val listeners: MutableList<(String) -> Unit> = CopyOnWriteArrayList()

    fun subscribe(listener: (String) -> Unit): AutoCloseable {
        listeners += listener
        return AutoCloseable { listeners -= listener }
    }
    fun publish(event: String) {
        for (l in listeners) l(event)
    }
}

private var calls = 0

/** One visit to the website. Its listener uses a property, so the bus keeps the full object. */
private class Visit(bus: VisitBus) : AutoCloseable {
    private val page = ByteArray(100_000)
    private val handle = bus.subscribe { calls++; page[0]++ }
    override fun close() = handle.close()
}

private fun usedMb(): Long {
    System.gc()
    val rt = Runtime.getRuntime()
    return (rt.totalMemory() - rt.freeMemory()) / 1_000_000
}

private fun day(name: String, close: Boolean) {
    val bus = VisitBus()
    val before = usedMb()
    repeat(1_000) {
        val visit = Visit(bus)
        if (close) visit.close()                                  // the visit ends, and its listener leaves
    }
    calls = 0
    bus.publish("rye bread")
    println("$name: one order makes $calls calls, and the visits hold ${usedMb() - before} MB")
    bus.publish("jam")                                            // the bus is still in use here
}

fun main() {
    day("nobody leaves", false)
    day("each one leaves", true)

    // a listener that wants only one order, and leaves while the bus calls it
    val bus = VisitBus()
    lateinit var handle: AutoCloseable
    handle = bus.subscribe { item ->
        println("first rye bread for Ana: $item")
        handle.close()
    }
    bus.subscribe { println("stock view: $it") }
    bus.subscribe { println("email: $it") }
    bus.publish("rye bread")
    bus.publish("jam")
}

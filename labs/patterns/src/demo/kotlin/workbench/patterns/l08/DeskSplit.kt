package workbench.patterns.l08

import java.util.concurrent.CopyOnWriteArrayList

// The order desk: first one method that calls everybody, and then an order, a bus and a stored slip.

private data class Order(val no: Int, val customer: String, val item: String)
private data class BakeSlip(val command: String, val order: Int)

private val book = mutableListOf<String>()
private val bakery = mutableListOf<String>()
private val slips = mutableListOf<BakeSlip>()                     // a table in the database of the shop

private fun chart(o: Order): Unit = throw IllegalStateException("the sales chart is down")

// the old desk: each part of the shop is called by name
private fun placeOld(o: Order) {
    book += "${o.customer}: ${o.item}"
    chart(o)
    bakery += o.item
}

private class DeskBus {
    private val listeners = CopyOnWriteArrayList<(Order) -> Unit>()
    fun subscribe(l: (Order) -> Unit) { listeners += l }
    fun publish(o: Order) {
        for (l in listeners) {
            try {
                l(o)
            } catch (e: RuntimeException) {
                println("  (a listener failed: ${e.message})")
            }
        }
    }
}

private val bus = DeskBus()

// the new desk: the order and the slip for the bakery are saved together, and the bus tells the others
private fun placeNew(o: Order) {
    book += "${o.customer}: ${o.item}"                            // in a real shop: these two lines in one transaction
    slips += BakeSlip("bake ${o.item}", o.no)
    bus.publish(o)                                                // listeners: the shop can lose these
}

fun main() {
    try {
        placeOld(Order(7781, "Ana", "rye bread"))
    } catch (e: IllegalStateException) {
        println("old desk: ${e.message}")
    }
    println("  book $book, bakery $bakery")

    book.clear()
    bus.subscribe(::chart)
    bus.subscribe { println("  stock view: one ${it.item} less") }
    println("new desk:")
    placeNew(Order(7781, "Ana", "rye bread"))
    println("  book $book, slips $slips")
}

package workbench.patterns.l10

// Each walk starts again, and a walk that stops early never gets to its finally block.

private val pages = mapOf(0 to StockPage(listOf("rye bread", "jam"), 1), 1 to StockPage(emptyList(), 2), 2 to StockPage(listOf("tea"), null))
private var pagesSent = 0
private fun fetch(cursor: Int): StockPage { pagesSent++; return pages.getValue(cursor) }

private val shelf = sequence {
    println("  connection: open")
    try {
        yieldAll(stock(::fetch))                                     // the sequence of PagingDemo
    } finally {
        println("  connection: closed")                              // only if the walk gets to the end
    }
}

private class Connection : AutoCloseable {
    init { println("  connection: open") }
    override fun close() = println("  connection: closed")
}

fun main() {
    println("count: ${shelf.count()}, pages sent: $pagesSent")
    shelf.count()
    println("a second walk, pages sent: $pagesSent")
    println("first: ${shelf.first()}")                               // the walk stops here
    Connection().use {                                               // the caller opens it, so the caller closes it
        println("first: ${stock(::fetch).first()}")
    }
}

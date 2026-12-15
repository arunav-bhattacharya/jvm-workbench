package workbench.patterns.l09

// A later handler throws. Does the complaint get its line in the book?

private val lines = mutableListOf<String>()

private val plainBook = Handler { c, next ->
    val r = next(c)
    lines += "${c.orderNo} -> ${r.from}"                             // only after a reply
    r
}
private val safeBook = Handler { c, next ->
    var from = "no reply"
    try {
        next(c).also { from = it.from }
    } finally {
        lines += "${c.orderNo} -> $from"                             // after a reply, and after an exception
    }
}
private val manager = Handler { _, _ -> throw IllegalStateException("the cash box is locked") }

private fun run(name: String, book: Handler) {
    lines.clear()
    val shopDesk = desk(listOf(book, manager)) { Reply("head office", "sorted") }
    try {
        shopDesk(Complaint("7781", "cracked teapot", 1_800, true))
    } catch (e: IllegalStateException) {
        println("$name$lines, and the caller gets: ${e.message}")
    }
}

fun main() {
    run("plain book:   ", plainBook)
    run("with finally: ", safeBook)
}

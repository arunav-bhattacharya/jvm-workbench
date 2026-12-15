package workbench.kotlin.l05.demo

/** A logbook with a name, so that you see which one gets the line. */
class NamedLogbook(private val name: String) : Logbook {
    override fun write(line: String) = println("$name: $line")
}

context(logbook: Logbook)
fun note(line: String) = logbook.write(line)

fun main() {
    val front = NamedLogbook("front desk")
    val back = NamedLogbook("back room")

    context(front) { note("one logbook") }
    context(front) {
        context(back) { note("two levels") }              // the nearest one gets the line
    }
    with(front) { note("a receiver is also good") }       // `this` of the block has the type Logbook

    // Two logbooks at one level. Remove the comment marks, and run.
    // context(front, back) { note("which one?") }
}

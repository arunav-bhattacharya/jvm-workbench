package workbench.patterns.l08

// Stored commands: a job sends them again after a crash, so the receiver must know a second copy.

private class Slip(val order: Int, val loaves: Int) { var sent = false }

private class Bakery(private val checks: Boolean) {
    private val done = mutableSetOf<Int>()
    var baked = 0
        private set

    fun bake(order: Int, loaves: Int) {
        if (checks && !done.add(order)) {
            println("  bakery: order $order is done, skip it")
            return
        }
        baked += loaves
        println("  bakery: bake $loaves for order $order")
    }
}

/** Sends each slip that has no mark, and then marks it. crash: the program stops between the two steps. */
private fun job(table: List<Slip>, bakery: Bakery, crash: Boolean) {
    for (slip in table) {
        if (slip.sent) continue
        bakery.bake(slip.order, slip.loaves)                      // 1. send
        if (crash) throw IllegalStateException("the job stopped before the mark")
        slip.sent = true                                          // 2. mark
    }
}

private fun day(name: String, bakery: Bakery) {
    println(name)
    val table = listOf(Slip(7781, 2))                             // a table in the database
    try {
        job(table, bakery, crash = true)
    } catch (e: IllegalStateException) {
        println("  ${e.message}")
    }
    job(table, bakery, crash = false)                             // the job starts again
    println("  loaves: ${bakery.baked}")
}

fun main() {
    day("the bakery bakes each slip", Bakery(checks = false))
    day("the bakery checks the order number", Bakery(checks = true))
}

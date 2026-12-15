package workbench.functional.l03.demo

/** A fake recipe site. It has a timeout on the first calls, and then it answers. */
class FlakySite(private var failuresLeft: Int) {
    var calls = 0
    fun fetch(recipe: String): String {
        calls++
        if (failuresLeft-- > 0) throw IllegalStateException("site timeout on call $calls")
        return "page:$recipe"
    }
}

/** The wrong form: `page` is a value. The fetch runs before this function starts. */
fun retryValue(times: Int, page: String): String {
    println("  the loop starts, with $times tries")
    return page
}

/** The work comes in as a function. The loop decides when to call it, and how many times. */
fun <T> retry(times: Int, block: () -> T): T {
    var last: Exception? = null
    repeat(times) { attempt ->
        try {
            return block()
        } catch (e: Exception) {
            last = e
            println("  attempt ${attempt + 1} failed: ${e.message}")
        }
    }
    throw IllegalStateException("gave up after $times attempts", last)
}

/** Runs the work one time, prints the time, and returns the result of the work. */
fun <T> timed(label: String, block: () -> T): T {
    val start = System.nanoTime()
    try {
        return block()
    } finally {
        println("  $label took %.2f ms".format((System.nanoTime() - start) / 1e6))
    }
}

fun main() {
    val first = FlakySite(failuresLeft = 2)
    try {
        retryValue(3, first.fetch("pancakes"))
    } catch (e: IllegalStateException) {
        println("retryValue: ${e.message}, calls: ${first.calls}")
    }

    val site = FlakySite(failuresLeft = 2)
    val page = timed("fetch with retry") { retry(3) { site.fetch("pancakes") } }
    println("retry: $page, calls: ${site.calls}")

    val down = FlakySite(failuresLeft = 5)
    try {
        retry(3) { down.fetch("waffles") }
    } catch (e: IllegalStateException) {
        println("retry: ${e.message}, cause: ${e.cause?.message}")
    }

    // The limit: the work runs again in full, with its side effects.
    var eggsTaken = 0
    retry(3) { eggsTaken++; if (eggsTaken == 1) throw IllegalStateException("the egg fell") }
    println("eggs taken for one egg: $eggsTaken")
}

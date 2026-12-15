package workbench.functional.l03.demo

/** `forEach` is inline, so `return` leaves firstHeavy. */
fun firstHeavy(grams: List<Int>): Int? {
    grams.forEach { g ->
        println("  looks at $g")
        if (g > 100) return g
    }
    return null
}

/** With a label, `return` leaves only the lambda, and the loop goes on. */
fun printLight(grams: List<Int>) {
    grams.forEach { g ->
        if (g > 100) return@forEach
        println("  light: $g")
    }
    println("  end of printLight")
}

/** `measured` is not inline. Wrong line: a `return` in its lambda. */
fun notInline(): Long {
    // measured { return 1L }
    return 2L
}

fun main() {
    val grams = listOf(50, 250, 30)
    println("firstHeavy: ${firstHeavy(grams)}")
    println("printLight:")
    printLight(grams)
    println("notInline: ${notInline()}")
}

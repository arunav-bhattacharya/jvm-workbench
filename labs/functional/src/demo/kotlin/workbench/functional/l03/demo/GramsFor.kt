package workbench.functional.l03.demo

/** The weight of one liter, in grams (about). The jug gives milliliters, and the scale gives grams. */
val WEIGHT_PER_LITER = mapOf("flour" to 530, "milk" to 1_030, "honey" to 1_420)

/** The two arguments together. */
fun grams(ingredient: String, ml: Int): Int = ml * WEIGHT_PER_LITER.getValue(ingredient) / 1_000

/** Partial application: give the ingredient now, and get a function of the volume. */
fun gramsFor(ingredient: String): (Int) -> Int {
    val perLiter = WEIGHT_PER_LITER.getValue(ingredient)    // one lookup, at this call
    return { ml -> ml * perLiter / 1_000 }
}

/** The same function with the lookup in the lambda. */
fun gramsForLate(ingredient: String): (Int) -> Int =
    { ml -> ml * WEIGHT_PER_LITER.getValue(ingredient) / 1_000 }

/** Currying: take one argument, and return a function that takes the next argument. */
val curriedGrams: (String) -> (Int) -> Int = { ingredient -> { ml -> grams(ingredient, ml) } }

fun attempt(label: String, block: () -> Any) {
    try { block(); println("$label: no error") } catch (e: NoSuchElementException) { println("$label: ${e.message}") }
}

fun main() {
    val honey = gramsFor("honey")
    println("gramsFor(\"honey\")(250)     = ${honey(250)}")
    println("curriedGrams(\"flour\")(500) = ${curriedGrams("flour")(500)}")
    println("jugs.map(honey)            = ${listOf(100, 250, 1_000).map(honey)}")

    // Two other ways to give one argument now.
    val milkGrams = { ml: Int -> grams("milk", ml) }
    println("a lambda that fixes milk   = ${milkGrams(250)}")
    println("named arguments            = ${grams(ml = 250, ingredient = "honey")}")

    // An ingredient that is not in the table. When does each form fail?
    attempt("gramsFor(\"sand\")") { gramsFor("sand") }
    attempt("gramsForLate(\"sand\")") { gramsForLate("sand") }
    attempt("gramsForLate(\"sand\")(250)") { gramsForLate("sand")(250) }
}

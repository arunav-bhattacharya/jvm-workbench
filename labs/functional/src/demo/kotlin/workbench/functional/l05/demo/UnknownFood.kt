package workbench.functional.l05.demo

/** One ingredient line of a recipe, and its row in the report. */
data class FoodLine(val recipeId: Int, val ingredient: String, val grams: Int)
data class Check(val recipeId: Int, val ingredient: String, val kcal: Int?)

private val kcalPer100g = mapOf("flour" to 364, "sugar" to 387, "butter" to 717)

/** Two million lines. Each thousandth line has an ingredient that the table does not know. */
private val lines = List(2_000_000) { i ->
    FoodLine(i / 8, if (i % 1_000 == 999) "sumac" else listOf("flour", "sugar", "butter")[i % 3], 10 + i % 490)
}

private var read = 0
private var built = 0
private fun check(line: FoodLine): Check { built++; return Check(line.recipeId, line.ingredient, kcalPer100g[line.ingredient]) }

/** A List chain. */
fun unknownEager(n: Int): List<Check> =
    lines.map { read++; check(it) }
        .filter { it.kcal == null }
        .take(n)

/** The same steps, one line at a time. */
fun unknownLazy(n: Int): List<Check> =
    lines.asSequence()
        .map { read++; check(it) }
        .filter { it.kcal == null }
        .take(n)
        .toList()

/** The cheap test first, so that only an unknown ingredient gets a Check. */
fun unknownCheapTestFirst(n: Int): List<Check> =
    lines.asSequence()
        .filter { read++; it.ingredient !in kcalPer100g }
        .map { check(it) }
        .take(n)
        .toList()

/** The heaviest unknown lines: the sort needs each line before it can give the first one. */
fun unknownHeaviest(n: Int): List<Check> =
    lines.asSequence()
        .filter { read++; it.ingredient !in kcalPer100g }
        .sortedByDescending { it.grams }
        .take(n)
        .map { check(it) }
        .toList()

private fun report(name: String, find: (Int) -> List<Check>) {
    read = 0; built = 0
    val found = find(20)
    println("%-18s read %,9d lines, built %,9d checks, found %d".format(name, read, built, found.size))
}

fun main() {
    report("List chain", ::unknownEager)
    report("Sequence", ::unknownLazy)
    report("cheap test first", ::unknownCheapTestFirst)
    report("heaviest 20", ::unknownHeaviest)
}

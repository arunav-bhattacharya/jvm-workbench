package workbench.functional.l03.demo

/** One saved adjustment of a cook: its kind, and a number. */
data class Row(val kind: String, val value: Int)

val myRows = listOf(
    Row("less", 10),        // 10 % less
    Row("atLeast", 10),     // not less than 10 g
    Row("atMost", 300),     // not more than 300 g
)

/** One row becomes one function. Nothing is weighed at this point. */
fun toStep(row: Row): (Int) -> Int = when (row.kind) {
    "less" -> { g -> g * (100 - row.value) / 100 }
    "atLeast" -> { g -> maxOf(g, row.value) }
    "atMost" -> { g -> minOf(g, row.value) }
    else -> throw IllegalArgumentException("unknown kind ${row.kind}")
}

/** The converter of the ingredient, and then each step, as one function. */
fun measure(ingredient: String, rows: List<Row>): (Int) -> Int =
    rows.map(::toStep).fold(gramsFor(ingredient)) { all, step -> all andThen step }

fun main() {
    val honey = measure("honey", myRows)
    for (ml in listOf(250, 5, 100)) println("$ml ml of honey -> ${honey(ml)} g")
    try {
        measure("honey", myRows + Row("doble", 2))
    } catch (e: IllegalArgumentException) {
        println("at the build of the function: ${e.message}")
    }
}

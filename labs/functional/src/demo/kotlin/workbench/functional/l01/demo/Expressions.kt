package workbench.functional.l01.demo

// A recipe book marks each recipe with one, two or three stars.
enum class Difficulty { EASY, MEDIUM, HARD }

/** Statement form: declare a `var`, and give it a value in each branch. */
fun difficultyStatement(stars: Int): Difficulty {
    var level: Difficulty
    if (stars == 1) level = Difficulty.EASY
    else if (stars == 2) level = Difficulty.MEDIUM
    else level = Difficulty.HARD
    return level
}

/** Expression form: the `when` is the value. */
fun difficultyOf(stars: Int): Difficulty = when (stars) {
    1 -> Difficulty.EASY
    2 -> Difficulty.MEDIUM
    else -> Difficulty.HARD
}

/** A `when` on an enum with each case has no `else`. */
fun minutesFor(level: Difficulty): Int = when (level) {
    Difficulty.EASY -> 15
    Difficulty.MEDIUM -> 40
    Difficulty.HARD -> 90
}

/** `try` is an expression: its value is the value of the `try` block, or of the `catch` block that ran. */
fun parseGrams(raw: String): Int = try {
    raw.toInt()
} catch (e: NumberFormatException) {
    -1
} finally {
    println("  finally ran for \"$raw\"")
}

// Wrong line 1: a `when` on an Int as a value, with no `else`.
// fun wrong1(stars: Int): Difficulty = when (stars) { 1 -> Difficulty.EASY; 2 -> Difficulty.MEDIUM }

// Wrong line 2: a `when` on the enum as a value, with one case less.
// fun wrong2(level: Difficulty): Int = when (level) { Difficulty.EASY -> 15; Difficulty.MEDIUM -> 40 }

// Wrong line 3: the statement form with one branch less.
// fun wrong3(stars: Int): Difficulty { var level: Difficulty; if (stars == 1) level = Difficulty.EASY; return level }

fun main() {
    for (stars in listOf(1, 2, 3)) {
        val level = difficultyOf(stars)
        println("$stars stars -> $level, ${minutesFor(level)} min (statement form: ${difficultyStatement(stars)})")
    }
    println("parseGrams(\"250\") = ${parseGrams("250")}")
    println("parseGrams(\"25O\") = ${parseGrams("25O")}")      // typed with a letter O
}

package workbench.functional.l03.demo

/** Runs this function, and then `next` on its result. */
infix fun <A, B, C> ((A) -> B).andThen(next: (B) -> C): (A) -> C = { a -> next(this(a)) }

val forSixGuests: (Int) -> Int = { it * 6 / 4 }          // the recipe serves four
val tenPercentLess: (Int) -> Int = { it * 90 / 100 }     // less sugar, rounded down
val atMostTheBag: (Int) -> Int = { minOf(it, 250) }      // the bag has only 250 g

// Wrong line: the Kotlin standard library has no `compose` for function types.
// val wrong = tenPercentLess compose forSixGuests

fun main() {
    val sugar = forSixGuests andThen tenPercentLess andThen atMostTheBag
    val capFirst = atMostTheBag andThen forSixGuests andThen tenPercentLess
    for (grams in listOf(100, 200)) {
        println("recipe says $grams g -> ${sugar(grams)} g   (cap first: ${capFirst(grams)} g)")
    }

    // One function from a list of steps. The start is the function that returns its input.
    val steps = listOf(forSixGuests, tenPercentLess, atMostTheBag)
    val fromList = steps.fold({ x: Int -> x }) { acc, step -> acc andThen step }
    println("fromList(200) = ${fromList(200)}")
}

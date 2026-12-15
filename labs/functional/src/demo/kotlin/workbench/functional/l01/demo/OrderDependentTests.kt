package workbench.functional.l01.demo

// Cupboard and Bag are in HiddenInputs.kt. Cupboard.flour is a global: a test can change it at any time.

/** The answer depends on the cupboard, and the cupboard is not in the parameter list. */
fun flourMissing(neededGrams: Int): Int = maxOf(neededGrams - Cupboard.flour.leftGrams, 0)

/** The same rule with each input as a parameter. */
fun flourMissing(neededGrams: Int, leftGrams: Int): Int = maxOf(neededGrams - leftGrams, 0)

fun verdict(expected: Int, got: Int): String = if (got == expected) "pass" else "FAIL (expected $expected, got $got)"

// Two small tests of the first function. The second test puts a new bag in the cupboard, and leaves it there.
fun halfBagTest(): String = verdict(800, flourMissing(1_500))

fun newBagTest(): String {
    Cupboard.flour = Cupboard.flour.copy(leftGrams = 1_700)   // a new 1 kg bag next to the old bag
    return verdict(0, flourMissing(1_500))
}

// The same two tests of the second function. Each test brings its own cupboard as a plain value.
fun halfBagPlainTest(): String = verdict(800, flourMissing(1_500, leftGrams = 700))

fun newBagPlainTest(): String = verdict(0, flourMissing(1_500, leftGrams = 1_700))

fun main(args: Array<String>) {
    val tests = listOf(
        "halfBag" to ::halfBagTest, "newBag" to ::newBagTest,
        "halfBag with plain values" to ::halfBagPlainTest, "newBag with plain values" to ::newBagPlainTest,
    )
    val order = if (args.firstOrNull() == "reverse") tests.reversed() else tests
    for ((name, test) in order) println("$name: ${test()}")
}

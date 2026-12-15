package workbench.functional.l01.demo

/** Pure: the result depends only on the argument, and the call changes nothing. */
fun batterGrams(pancakes: Int): Int {
    // println("weighing batter")                // a side effect: remove the slashes, and count the lines
    return pancakes * 55
}

/** Impure: the call takes one egg out of the fridge. This fake fridge counts the eggs. */
object FakeFridge {
    var taken = 0
    fun takeEgg(): String {
        taken++
        return "egg_$taken"
    }
}

fun main() {
    // 1. A call of a pure function and its value give the same program.
    val b = batterGrams(8)
    println("batterGrams(8) + batterGrams(8) = ${batterGrams(8) + batterGrams(8)}")
    println("val b = batterGrams(8); b + b   = ${b + b}")

    // 2. The same change on an impure call gives a different program.
    val e = FakeFridge.takeEgg()
    println("val e = takeEgg(); listOf(e, e)  -> ${listOf(e, e)}, eggs taken: ${FakeFridge.taken}")

    FakeFridge.taken = 0
    val both = listOf(FakeFridge.takeEgg(), FakeFridge.takeEgg())
    println("listOf(takeEgg(), takeEgg())     -> $both, eggs taken: ${FakeFridge.taken}")
}

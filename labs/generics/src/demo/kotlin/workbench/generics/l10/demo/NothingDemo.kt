package workbench.generics.l10.demo

/** A function that always throws. Its result type is Nothing, the type with no values. */
fun fail(reason: String): Nothing = throw IllegalArgumentException(reason)

fun main() {
    // 1. Nothing is a subtype of Long, so the full expression is a Long.
    val grams: Long = "180".toLongOrNull() ?: fail("not a number")
    println("grams = $grams")

    // 2. One empty list fits each element type, because List has out and Nothing is a subtype of each type.
    val empty: List<Nothing> = emptyList()
    val apples: List<Apple> = empty
    val lemons: List<Lemon> = empty
    println("apples = $apples, one object? ${(apples as Any) === lemons}")

    // 3. The type of the literal null is Nothing?, so null fits each nullable type.
    val none: Nothing? = null
    val name: String? = none
    println("name = $name")

    // 4. A Nothing gives no value: the function throws.
    try {
        val bad: Long = "x".toLongOrNull() ?: fail("not a number: x")
        println(bad)
    } catch (e: IllegalArgumentException) {
        println("IllegalArgumentException: ${e.message}")
    }
}

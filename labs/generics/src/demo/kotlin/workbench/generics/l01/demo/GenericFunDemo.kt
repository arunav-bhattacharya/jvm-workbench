package workbench.generics.l01.demo

/** Generic functions: a function with a blank of its own. */

// <T> declares the blank. List<T> and T? use it, so the two are the same type.
fun <T> firstOrNull(items: List<T>): T? = if (items.isEmpty()) null else items[0]

// two blanks: T is the item, K is the key. The lambda of the caller decides K.
fun <T, K> countBy(items: List<T>, key: (T) -> K): Map<K, Int> {
    val counts = LinkedHashMap<K, Int>()
    for (item in items) counts[key(item)] = (counts[key(item)] ?: 0) + 1
    return counts
}

/** T is the blank of the class. R is the blank of one call of refill. */
class Jar<T>(val content: T) {
    fun <R> refill(f: (T) -> R): Jar<R> = Jar(f(content))
}

fun main() {
    val first = firstOrNull(listOf("Gala", "Fuji"))             // String?
    println("first on the list: $first")
    println("first of an empty list: ${firstOrNull(emptyList<Int>())}")
    println("by first letter: ${countBy(listOf("Gala", "Fuji", "Granny Smith")) { it.first() }}")
    val grams = Jar("180").refill { it.toInt() }                // Jar<Int>
    println("refill: ${grams.content + 20} g")

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // val name: String = firstOrNull(listOf("Gala"))
    // val text: String? = firstOrNull(listOf(1, 2))
}

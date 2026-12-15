package workbench.generics.l02.demo

import java.time.LocalDate

/** The bound T : Comparable<T> means "T can be compared with another T", so > is allowed. */
fun <T : Comparable<T>> maxOf2(a: T, b: T): T = if (a > b) a else b

/** No bound: the caller gives the order as a Comparator. */
fun <T> maxWith(a: T, b: T, order: Comparator<T>): T = if (order.compare(a, b) >= 0) a else b

/** A type of your own with a natural order: by weight. */
data class Grams(val value: Int) : Comparable<Grams> {
    override fun compareTo(other: Grams): Int = value.compareTo(other.value)
}

fun main() {
    println(maxOf2(180, 150))
    println(maxOf2("Gala", "Fuji"))
    println(maxOf2(LocalDate.of(2026, 11, 2), LocalDate.of(2026, 10, 30)))
    println(maxOf2(Grams(180), Grams(150)))
    // an Apple has no natural order, so the caller says "by weight"
    println(maxWith(Apple("Gala", 180), Apple("Fuji", 150), compareBy { it.grams }))

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // println(maxOf2(1, "a"))
    // println(maxOf2(Apple("Gala", 180), Apple("Fuji", 150)))
    // val ordered = listOf(Apple("Gala", 180), Apple("Fuji", 150)).sorted()
}

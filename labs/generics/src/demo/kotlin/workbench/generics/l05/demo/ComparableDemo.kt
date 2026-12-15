package workbench.generics.l05.demo

import java.time.LocalDate

/** The bound says Comparable<T>. The Comparable of Kotlin has `in` on its declaration. */
fun <T : Comparable<T>> maxOf2(a: T, b: T): T = if (a >= b) a else b

/** An order for each fruit, by weight. */
class ByGrams(val grams: Int) : Comparable<Fruit> {
    override fun compareTo(other: Fruit) = grams.compareTo(other.grams)
}

fun main() {
    // LocalDate implements Comparable<ChronoLocalDate>, and not Comparable<LocalDate>
    val latest: LocalDate = maxOf2(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 11, 20))
    println(latest)

    val forFruit: Comparable<Fruit> = ByGrams(160)
    val forApples: Comparable<Apple> = forFruit        // no `in` at the use: the declaration has it
    println("160 g against a Gala of 180 g: ${forApples.compareTo(Apple("Gala", 180))}")
}

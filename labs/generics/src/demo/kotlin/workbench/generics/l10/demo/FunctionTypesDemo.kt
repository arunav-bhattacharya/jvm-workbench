package workbench.generics.l10.demo

import java.math.BigDecimal

/** A short name for a function type. It is no new type: a Listener<Apple> is an (Apple) -> Unit. */
typealias Listener<E> = (E) -> Unit

fun <A, B, C> andThen(first: (A) -> B, second: (B) -> C): (A) -> C = { a -> second(first(a)) }

/** An alias can be in a class (stable in Kotlin 2.3.0). It cannot use the T of the class. */
class Bell<T> {
    typealias Weigher = (Fruit) -> Int
    // typealias Hook = (T) -> Unit                         // wrong line 2
}

fun main() {
    // 1. describe takes an Any, so it also takes a Long. A String is a CharSequence.
    val toGrams: (String) -> Long = { BigDecimal(it).movePointRight(3).longValueExact() }   // kilograms to grams
    val describe: (Any) -> String = { "<$it>" }
    val pipeline: (String) -> CharSequence = andThen(toGrams, describe)
    println("pipeline(\"1.25\") = ${pipeline("1.25")}")

    // 2. The alias has the in of the function type: a listener for each fruit is a listener for apples.
    val counter: Listener<Fruit> = { println("count ${it.name}") }
    val forApples: Listener<Apple> = counter
    forApples(Apple("Gala", 180))

    // 3. The alias and the function type are one type.
    val plain: (Apple) -> Unit = forApples
    plain(Apple("Fuji", 150))
    val weigher: Bell.Weigher = { it.grams }
    println("weigher: ${weigher(Apple("Gala", 180))}")

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // val tooStrict: (Any) -> String = andThen(toGrams, describe)
}

package workbench.generics.l02.demo

import java.time.LocalDate

/** The worked example of the lesson: a range from start to end, for each type with an order. */
class Span<T : Comparable<T>>(val start: T, val end: T) {
    init { require(start <= end) { "start $start is after end $end" } }

    /** Lets you write `x in span`. Each comparison comes from the bound. */
    operator fun contains(value: T): Boolean = start <= value && value <= end
}

// Wrong move. Remove the two slashes, predict the error, then run.
// class LooseSpan<T>(val start: T, val end: T) { operator fun contains(value: T) = start <= value }

fun main() {
    val frontShelf = Span(150, 250)
    println("180 g on the front shelf: ${180 in frontShelf}")
    val sale = Span(LocalDate.of(2026, 11, 2), LocalDate.of(2026, 11, 6))
    println("4 November in the sale: ${LocalDate.of(2026, 11, 4) in sale}")
    val heavy = Span(Grams(150), Grams(250))
    println("270 g between 150 g and 250 g: ${Grams(270) in heavy}")
    try {
        Span("b", "a")
    } catch (e: IllegalArgumentException) {
        println("IllegalArgumentException: ${e.message}")
    }

    // Wrong move. Remove the two slashes, predict the error, then run.
    // val mixed = Span(1, "z")
}

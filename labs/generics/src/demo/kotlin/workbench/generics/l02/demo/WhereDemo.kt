package workbench.generics.l02.demo

/** Two bounds at once: T must be a CharSequence AND Comparable to itself. */
fun <T> sortedLabel(a: T, b: T): String where T : CharSequence, T : Comparable<T> =
    if (a < b) "$a (${a.length}) then $b (${b.length})" else "$b (${b.length}) then $a (${a.length})"

/** One class and one interface: Kotlin accepts the two bounds in this order and in the other order. */
fun <T> clampToZero(x: T): T where T : Comparable<T>, T : Number = x

fun main() {
    println(sortedLabel("kiwi", "fig"))
    println(sortedLabel(StringBuilder("plum"), StringBuilder("lime")))   // does this compile? predict first
    println(clampToZero(7))

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // println(sortedLabel(42, 7))
    // fun <T> numberOrError(t: T) where T : Number, T : Exception {}
    // fun <T, U> pick(u: U) where U : T, U : Comparable<U> {}
}

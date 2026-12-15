package workbench.generics.l07.demo

/** A delivery note comes from a text file as an Any?. This function finds out what it is. */
fun shape(note: Any?): String = when (note) {
    null -> "empty"
    is Map<*, *> -> "a map with keys ${note.keys}"           // here, note is a Map<*, *>
    is List<*> -> "a list of ${note.size}"                   // here, note is a List<*>
    else -> "a single value: $note"
}

/** Checks each element. It does not trust the type of the list. */
fun weightsIn(note: Any?): List<Int> {
    if (note !is List<*>) return emptyList()
    return note.mapNotNull { it as? Int }                    // as? gives null for a value that is not an Int
}

fun main() {
    val note: Any? = mapOf("supplier" to "Hillside Orchard", "weights" to listOf(180, "bruised", 150))
    println(shape(note))
    println(shape(listOf(1, 2, 3)))
    println(shape(42))

    val weights = (note as Map<*, *>)["weights"]
    println("weights = ${weightsIn(weights)}")

    // Wrong line. Remove the slashes, predict the error, and run.
    // if (weights is List<Int>) println("a list of weights")

    @Suppress("UNCHECKED_CAST")
    val trusted = weights as List<Int>                       // the cast passes, also with "bruised" in the list
    try {
        println("sum = ${trusted.sum()}")
    } catch (e: ClassCastException) {
        println("sum: ClassCastException")
    }
}

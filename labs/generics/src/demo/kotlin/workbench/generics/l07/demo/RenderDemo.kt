package workbench.generics.l07.demo

/** The first draft: a map of Any? to Any?. */
fun renderAny(map: Map<Any?, Any?>): String = map.toString()

/** One star for each type parameter. It only reads the keys and the values. */
fun renderFlat(map: Map<*, *>): String =
    map.entries
        .sortedBy { it.key.toString() }           // a key is an Any?
        .joinToString(", ", "{", "}") { (k, v) -> "$k=$v" }

/** The same, and a value that is a map gets the same form. */
fun render(map: Map<*, *>): String =
    map.entries
        .sortedBy { it.key.toString() }
        .joinToString(", ", "{", "}") { (k, v) ->
            val shown = if (v is Map<*, *>) render(v) else v.toString()   // here, v is a Map<*, *>
            "$k=$shown"
        }

fun main() {
    val small: Map<String, Int> = mapOf("crates" to 4)

    // Wrong line. Remove the slashes, predict the error, and run.
    // println(renderAny(small))

    val note = mapOf("crates" to 4, "apple" to mapOf("name" to "Gala", "grams" to 180))
    println("flat: ${renderFlat(small)} ${renderFlat(note)}")
    println("full: ${render(note)} ${render(mapOf(1 to null))}")
}

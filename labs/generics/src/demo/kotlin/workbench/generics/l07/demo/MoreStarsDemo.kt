package workbench.generics.l07.demo

import kotlin.reflect.typeOf

/** Inside this function, the unknown type has a name: T. */
fun <T> swap(list: MutableList<T>, i: Int, j: Int) {
    val keep = list[i]
    list[i] = list[j]
    list[j] = keep
}

fun main() {
    val unlabeled: MutableList<*> = mutableListOf("Gala", "Fuji")
    swap(unlabeled, 0, 1)
    println("after swap: $unlabeled")

    val note: Map<*, *> = mapOf("crates" to 4)
    println("note[\"crates\"] = ${note["crates"]}")

    val length: Function1<String, *> = { s: String -> s.length }
    val size: Any? = length("Gala")                    // the argument type is known, and the result is an Any?
    println("length: $size")

    println("typeOf<List<*>>: ${typeOf<List<*>>().arguments}")

    val names: Collection<String> = listOf("Gala")
    println("names is List<String>: ${names is List<String>}")   // the compiler knows String already
}

// Remove the slashes of one line at a time, predict the error, and run.
// fun callUnknown(label: Function1<*, String>) = label(7)              // wrong line 1
// fun compareUnknown(grams: Comparable<*>) = grams.compareTo(150)      // wrong line 2

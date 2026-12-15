package workbench.generics.l07.demo

/** Prints a list of any type. It does not use the element type, so it says `*`. */
fun printAll(items: List<*>) {
    for (item in items) println("  $item")      // item is an Any?
}

/** Empties a crate of any type. clear() takes no element, so the star allows it. */
fun empty(crate: MutableList<*>): Int {
    val n = crate.size
    crate.clear()
    return n
}

fun main() {
    val varieties: MutableList<String> = mutableListOf("Gala", "Fuji")
    val weights: MutableList<Int> = mutableListOf(180, 150, 120)
    printAll(varieties)
    printAll(weights)

    val unlabeled: MutableList<*> = varieties
    val first: Any? = unlabeled[0]              // a read gives an Any?
    println("first = $first, emptied ${empty(varieties)} names and ${empty(weights)} weights")

    // Remove the slashes of one line at a time, predict the error, and run.
    // unlabeled.add("Eureka")                  // wrong line 1
    // unlabeled.add(null)                      // wrong line 2
    // val name: String = unlabeled[0]          // wrong line 3
}

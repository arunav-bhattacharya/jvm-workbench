package workbench.patterns.l10

// An iterator knows about its own remove, and not about a change of the list.

fun main() {
    val shelf = mutableListOf("tea", "jam", "milk")
    val walk = shelf.iterator()
    while (walk.hasNext()) if (walk.next() == "tea") walk.remove()       // through the iterator
    println("through the iterator: $shelf")

    val second = mutableListOf("tea", "jam", "milk")
    try {
        for (item in second) if (item == "tea") second.remove(item)      // through the list
        println("through the list: $second")
    } catch (e: ConcurrentModificationException) {
        println("through the list: ${e.javaClass.simpleName}")
    }
}

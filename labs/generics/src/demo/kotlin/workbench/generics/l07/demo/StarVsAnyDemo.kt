package workbench.generics.l07.demo

/** Puts a String into the list. So it needs a list that takes each value. */
fun addPriceTag(list: MutableList<Any?>) {
    list.add("price tag")
}

/** Only counts. So it takes a mutable list of any type. */
fun countItems(list: MutableList<*>): Int = list.size

fun main() {
    val drawer: MutableList<Any?> = mutableListOf("pencil", 3, null)     // the drawer takes each value
    val varieties: MutableList<String> = mutableListOf("Gala")

    addPriceTag(drawer)
    println("drawer = $drawer")
    println("countItems(varieties) = ${countItems(varieties)}, countItems(drawer) = ${countItems(drawer)}")

    // A read-only List has `out` on its declaration. So here, * and Any? accept the same lists.
    val a: List<Any?> = varieties
    val b: List<*> = varieties
    println("a = $a, b = $b")

    // Wrong line. Remove the slashes, predict the error, and run.
    // addPriceTag(varieties)
}

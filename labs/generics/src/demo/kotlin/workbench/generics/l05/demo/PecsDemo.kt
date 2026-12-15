package workbench.generics.l05.demo

/** Copy from a producer into a consumer: `from` only gives a T, and `to` only takes a T. */
fun <T> copyInto(from: List<T>, to: MutableList<in T>) {   // List has `out` on its declaration; MutableList gets `in` here
    for (x in from) to.add(x)
}

/** The drill: one function with each kind of parameter. */
fun stockUp(
    source: List<Fruit>,                  // 1: gives fruit. List has `out` on its declaration
    bag: MutableList<in Fruit>,           // 2: takes fruit
    order: Comparator<in Fruit>,          // 3: takes fruit, to compare two of them
    onArrival: (Fruit) -> Unit,           // 4: a function type takes its parameter in
    crate: MutableList<Fruit>             // 5: gives and takes: the plain type
) {
    for (f in source.sortedWith(order)) {
        bag.add(f)
        onArrival(f)
    }
    crate.add(crate[0])
}

fun main() {
    val apples: List<Apple> = listOf(Apple("Gala", 180), Apple("Fuji", 150))
    val shelf: MutableList<Fruit> = mutableListOf(Lemon("Eureka", 120))
    val anything: MutableList<Any> = mutableListOf("a paper bag")

    copyInto(apples, shelf)           // a MutableList<Fruit> takes apples
    copyInto(apples, anything)
    println("shelf = $shelf, anything = $anything")

    // Wrong line. Remove the slashes, predict the error, and run.
    // copyInto(shelf, mutableListOf<Apple>())

    val bag = mutableListOf<Any>()
    val crate: MutableList<Fruit> = mutableListOf(Lemon("Eureka", 95))
    stockUp(apples, bag, compareBy { it.grams }, { println("arrived: $it") }, crate)
    println("bag = $bag, crate = $crate")
}

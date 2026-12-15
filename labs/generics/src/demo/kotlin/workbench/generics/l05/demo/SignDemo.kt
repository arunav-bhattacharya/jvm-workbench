package workbench.generics.l05.demo

/** In a type with `in T`, T appears only where values go in. Remove the slashes of one numbered line at a time. */
interface SortingBin<in T> {
    fun drop(item: T)                                       // a parameter: an in-position
    fun dropAll(items: List<T>)                             // a List<out E> in a parameter: an in-position
    fun dropper(): (T) -> Unit                              // the parameter of a result: an in-position
    // fun peek(): T = TODO()                               // 1
    // val last: T get() = TODO()                           // 2
    // fun forEachInside(f: (T) -> Unit) {}                 // 3
    // fun keepIf(p: (T) -> Boolean): SortingBin<T> = this  // 4
    // fun dropInto(crate: MutableList<T>) {}               // 5
}

/** The mirror: in a type with `out T`, T appears only where values come out. */
interface Chute<out T> {
    fun next(): T                                           // a return type: an out-position
    fun each(f: (T) -> Unit)                                // the parameter of a parameter: an out-position
    fun isBefore(other: Comparable<T>): Boolean             // a Comparable<in T> in a parameter: an out-position
    // fun pushAll(items: List<T>) {}                       // 6
    // fun pusher(): (T) -> Unit = {}                       // 7
}

class CountingBin : SortingBin<Fruit> {
    var grams = 0
        private set
    override fun drop(item: Fruit) { grams += item.grams }
    override fun dropAll(items: List<Fruit>) { for (f in items) drop(f) }
    override fun dropper(): (Fruit) -> Unit = { drop(it) }
}

fun main() {
    val counting = CountingBin()
    val forApples: SortingBin<Apple> = counting             // a SortingBin<Fruit> is a SortingBin<Apple>
    forApples.drop(Apple("Gala", 180))
    forApples.dropAll(listOf(Apple("Fuji", 150)))
    val drop: (Apple) -> Unit = forApples.dropper()
    drop(Apple("Fuji", 140))
    println("the bin holds ${counting.grams} g")
}

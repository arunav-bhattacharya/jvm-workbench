package workbench.generics.l06.demo

/** It takes a T in, and gives a T out. So the class stays invariant. */
class Crate<T> {
    private val items = mutableListOf<T>()
    fun put(item: T) { items += item }
    fun top(): T = items.last()
}

/** The same class with `out`. Remove the slashes to see the error. */
// class OutCrate<out T>(private val items: MutableList<T>) { fun put(item: T) { items += item } }    // line 1

/** Only takes out: a Crate<Apple> passes. */
fun topName(crate: Crate<out Fruit>): String = crate.top().name

/** Only puts apples in: a Crate<Fruit> passes. */
fun putApple(crate: Crate<in Apple>, name: String, grams: Int) = crate.put(Apple(name, grams))

fun main() {
    val apples = Crate<Apple>()
    val mixed = Crate<Fruit>()
    mixed.put(Lemon("Eureka", 120))

    putApple(apples, "Gala", 180)
    putApple(mixed, "Fuji", 150)
    println("${topName(apples)} ${topName(mixed)}")

    // Line 2. Remove the slashes, predict the error, and run.
    // val strict: Crate<Fruit> = apples
}

// Predict a warning or an error for each line. Then turn on one line at a time.
// fun redundant(fruit: List<out Fruit>) {}          // line 3
// fun conflicting(fruit: List<in Fruit>) {}         // line 4
// fun <out T> onFunction(t: T) {}                   // line 5

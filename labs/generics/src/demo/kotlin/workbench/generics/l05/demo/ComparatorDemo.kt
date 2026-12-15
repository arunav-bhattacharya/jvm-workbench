package workbench.generics.l05.demo

/** One comparator for all fruit. It sorts a list of apples and a list of lemons. */
val byWeight: Comparator<Fruit> = compareBy { it.grams }

/** A helper of your own, with `in` at the use: a comparator of T, or of a supertype of T. */
fun <T> lightest(items: List<T>, order: Comparator<in T>): T = items.minWithOrNull(order)!!

/** The same helper with no `in`. */
fun <T> lightestStrict(items: List<T>, order: Comparator<T>): T = items.minWithOrNull(order)!!

fun main() {
    val apples = listOf(Apple("Gala", 180), Apple("Fuji", 150))
    val lemons = listOf(Lemon("Eureka", 120), Lemon("Eureka", 95))

    // sortedWith takes a Comparator<in T>
    println(apples.sortedWith(byWeight).map { "${it.name} ${it.grams} g" })
    println(lemons.sortedWith(byWeight).map { "${it.name} ${it.grams} g" })

    val forApples: Comparator<in Apple> = byWeight     // correct, with `in` at the use
    println("forApples compares Gala with Fuji: ${forApples.compare(apples[0], apples[1])}")

    val light: Apple = lightest(apples, byWeight)      // T is Apple
    val loose = lightestStrict(apples, byWeight)       // T is Fruit: the result is a Fruit
    println("lightest: $light, lightestStrict: $loose")

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // val strict: Comparator<Apple> = byWeight

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // val lost: Apple = lightestStrict(apples, byWeight)
}

package workbench.generics.l02.demo

interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit
data class Lemon(override val name: String, override val grams: Int) : Fruit

/** Has a name and a weight, and does not say that it is a Fruit. */
data class Pebble(val name: String, val grams: Int)

/** The bound T : Fruit means "T is Fruit or a subtype of it", so .grams is allowed. */
fun <T : Fruit> heavier(a: T, b: T): T = if (a.grams >= b.grams) a else b

/** No type parameter: two Fruit go in, and a Fruit comes out. */
fun heavierFruit(a: Fruit, b: Fruit): Fruit = if (a.grams >= b.grams) a else b

fun main() {
    val apple: Apple = heavier(Apple("Gala", 180), Apple("Fuji", 150))        // two apples in, an Apple out
    println("heavier: $apple")
    val fruit: Fruit = heavierFruit(Apple("Gala", 180), Apple("Fuji", 150))   // two apples in, a Fruit out
    println("heavierFruit: $fruit")
    println("an apple and a lemon: ${heavier(Apple("Gala", 180), Lemon("Eureka", 120))}")

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // println(heavier("Gala", "Fuji"))
    // println(heavier(Pebble("grey", 200), Pebble("white", 90)))
    // val lost: Apple = heavierFruit(Apple("Gala", 180), Apple("Fuji", 150))
    // val probe: Int = heavier(Apple("Gala", 180), Lemon("Eureka", 120))
}

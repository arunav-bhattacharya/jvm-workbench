package workbench.generics.l06.demo

// The fruit of the shop, for each demo of this lesson. The Java twins use these Kotlin types too.
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name                 // prints "Gala", not "Apple(name=Gala, grams=180)"
}
data class Lemon(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name
}

/** The first draft: two plain types. */
fun copyPlain(from: Array<Fruit>, to: Array<Fruit>) {
    for (i in from.indices) to[i] = from[i]
}

/** This function only reads `from`. So it asks for a view of the array that gives items, and takes none. */
fun copyRow(from: Array<out Fruit>, to: Array<Fruit>) {
    for (i in from.indices) to[i] = from[i]      // from[i] is a Fruit
    // from[0] = Lemon("Eureka", 95)             // wrong line 2
}

fun main() {
    val apples: Array<Apple> = arrayOf(Apple("Gala", 180), Apple("Fuji", 150))
    val window: Array<Fruit> = arrayOf(Lemon("Eureka", 120), Lemon("Eureka", 95))
    val lemons: Array<Lemon> = arrayOf(Lemon("Eureka", 120), Lemon("Eureka", 95))
    copyRow(apples, window)                      // an Array<Apple> passes as an Array<out Fruit>
    println("window: ${window.joinToString()}")

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // copyPlain(apples, window)

    // Wrong line 3. The array of lemons cannot take an apple.
    // copyRow(apples, lemons)
}

package workbench.generics.l08.demo

// The fruit of the shop, for the demos of this lesson. The Java twins use these Kotlin types too.
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name                 // prints "Gala", not "Apple(name=Gala, grams=180)"
}
data class Lemon(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name
}

/** inline copies the body to each call. reified puts the class of the call into that copy. */
inline fun <reified T> Any?.isA(): Boolean = this is T

inline fun <reified T : Any> nameOf(): String = T::class.java.simpleName

fun main() {
    val delivery: List<Any?> = listOf(Apple("Gala", 180), "a paper bag", null, Lemon("Eureka", 120), Apple("Fuji", 150))

    println("Gala isA<Apple>() = ${delivery[0].isA<Apple>()}, the bag isA<Apple>() = ${delivery[1].isA<Apple>()}")
    println("apples: ${delivery.filterIsInstance<Apple>()}")     // from the standard library, with a reified T
    println("lemons: ${delivery.filterIsInstance<Lemon>()}")
    println("nameOf<Lemon>() = ${nameOf<Lemon>()}")
}

// Remove the slashes of one line at a time, predict the error, and run.
// inline fun <T> Any?.isOnlyInline(): Boolean = this is T      // wrong line 1
// fun <reified T> notInline(x: Any): Boolean = x is T          // wrong line 2

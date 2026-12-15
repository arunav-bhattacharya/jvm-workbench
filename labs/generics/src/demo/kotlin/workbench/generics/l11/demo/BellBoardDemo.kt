package workbench.generics.l11.demo

import kotlin.reflect.KClass
import kotlin.reflect.safeCast

// The fruit of the shop, for the demos of this lesson. The Java twins use these types too.
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit
data class Lemon(override val name: String, override val grams: Int) : Fruit

/** A small board of bells: one list of adapters. Each adapter checks the class of the fruit. */
class Bells {
    private val adapters = mutableListOf<(Fruit) -> Unit>()

    fun <E : Fruit> listen(type: KClass<E>, listener: (E) -> Unit) {
        // adapters.add(listener)                                    // wrong line 1
        adapters.add { item -> type.safeCast(item)?.let(listener) }  // the adapter: it takes each fruit, and gives only an E
    }

    fun ring(item: Fruit) = adapters.forEach { it(item) }
}

/** A class and a listener in one pair. The pair keeps the lambda, so the lambda must be an object: noinline. */
inline fun <reified E : Fruit> entry(noinline listener: (E) -> Unit) = E::class to listener
// inline fun <reified E : Fruit> noEntry(listener: (E) -> Unit) = E::class to listener   // wrong line 2

fun main() {
    val bells = Bells()
    val stockCount: (Fruit) -> Unit = { println("stock: one more ${it.name}") }
    bells.listen(Apple::class) { println("sign for ${it.name}, ${it.grams} g") }
    bells.listen(Apple::class, stockCount)          // this listener takes each Fruit, so it also takes an Apple
    val (type, lemonTray) = entry<Lemon> { println("lemon tray: ${it.name}") }
    bells.listen(type, lemonTray)

    bells.ring(Apple("Gala", 180))
    bells.ring(Lemon("Eureka", 120))

    // Wrong line 3. Remove the slashes, predict the error, and run.
    // bells.listen(Fruit::class) { a: Apple -> println(a.name) }
}

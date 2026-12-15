package workbench.generics.l11.demo

/** A board with a cast in the place of the adapter. It compiles, and it is broken. */
class CastBells {
    private val listeners = mutableListOf<(Fruit) -> Unit>()

    @Suppress("UNCHECKED_CAST")
    fun <E : Fruit> listen(listener: (E) -> Unit) {
        listeners.add(listener as (Fruit) -> Unit)    // the cast checks nothing
    }

    fun ring(item: Fruit) = listeners.forEach { it(item) }
}

fun main() {
    val bells = CastBells()
    bells.listen<Apple> { println("sign for ${it.name}") }
    println("the listener is on the board")

    bells.ring(Apple("Gala", 180))
    try {
        bells.ring(Lemon("Eureka", 120))              // the error comes here, not at the cast
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message?.substringBefore(" (")}")
    }
}

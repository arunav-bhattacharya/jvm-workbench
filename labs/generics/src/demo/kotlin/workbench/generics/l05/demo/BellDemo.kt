package workbench.generics.l05.demo

/** The bell by the back door. It calls each listener with the item that arrives. */
class DeliveryBell<E> {
    private val listeners = ArrayList<(E) -> Unit>()

    fun listen(listener: (E) -> Unit) {
        listeners.add(listener)
    }

    fun ring(item: E): Int {
        for (l in listeners) l(item)
        return listeners.size
    }
}

val appleSign: (Apple) -> Unit = { println("sign: ${it.name}, ${it.grams} g") }
val stockCount: (Fruit) -> Unit = { println("stock: ${it.name}") }

fun main() {
    val apples = DeliveryBell<Apple>()
    apples.listen(appleSign)
    apples.listen(stockCount)               // a (Fruit) -> Unit is an (Apple) -> Unit
    println("listeners called: ${apples.ring(Apple("Gala", 180))}")

    val allFruit = DeliveryBell<Fruit>()
    allFruit.listen(stockCount)
    println("listeners called: ${allFruit.ring(Lemon("Eureka", 120))}")

    // Wrong line. Remove the slashes, predict the error, and run.
    // allFruit.listen(appleSign)
}

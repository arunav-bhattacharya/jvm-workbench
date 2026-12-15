package workbench.generics.l03.demo

/** The worked example of the lesson. (Fruit, Apple, Lemon: see InvarianceDemo.kt.) */

/** Writes to the order: it needs a list that takes each fruit. */
fun addFreeLemon(order: MutableList<Fruit>) { order.add(Lemon("Eureka")) }

/** Only reads the order: a read-only list is enough. */
fun namesOf(order: List<Fruit>): String = order.joinToString { it.name }

fun main() {
    val apples: MutableList<Apple> = mutableListOf(Apple("Gala"), Apple("Fuji"))

    // Wrong move. Remove the two slashes, predict the error, then run.
    // addFreeLemon(apples)

    println("the crate: ${namesOf(apples)}")           // compiles: the function only reads

    val order: MutableList<Fruit> = apples.toMutableList()   // a new list, with the label "fruit"
    addFreeLemon(order)
    println("the order: ${namesOf(order)}")
    println("the crate still holds ${apples.size} apples")
}

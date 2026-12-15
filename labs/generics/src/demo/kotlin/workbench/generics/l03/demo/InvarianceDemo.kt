package workbench.generics.l03.demo

// The fruit of the shop, for each Kotlin demo of this lesson
interface Fruit { val name: String }
data class Apple(override val name: String) : Fruit
data class Lemon(override val name: String) : Fruit

/** What goes wrong when a crate of apples is used as a crate of fruit? Go around the check, and see. */
fun main() {
    val apples: MutableList<Apple> = mutableListOf(Apple("Gala"))

    // Step 1: remove the two slashes of the next line, and run. The compiler refuses it.
    // val view: MutableList<Fruit> = apples

    // Step 2: force it with an unchecked cast. This compiles, with a warning.
    @Suppress("UNCHECKED_CAST")
    val anyFruit = apples as MutableList<Fruit>
    println("one crate, two labels: ${anyFruit === apples}")
    anyFruit.add(Lemon("Eureka"))              // correct for a crate of fruit
    println("the apple crate holds ${apples.size} items, and nothing failed yet")

    try {
        val second: Apple = apples[1]          // the compiler put a cast to Apple here
        println("second apple: ${second.name}")
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message}")
    }

    // The title of the lesson, with the widest types
    val varieties: MutableList<String> = mutableListOf("Gala")
    // val anything: MutableList<Any> = varieties
    println("varieties: $varieties")
}

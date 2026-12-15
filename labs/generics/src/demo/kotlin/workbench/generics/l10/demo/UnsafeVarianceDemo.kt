package workbench.generics.l10.demo

// The shop's fruit, used by the demos of this lesson (the Java twins use these Kotlin types too)
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit { override fun toString() = name }
data class Lemon(override val name: String, override val grams: Int) : Fruit { override fun toString() = name }

/** A display case with a glass front: out T. The annotation makes a slot in the glass, and add() puts a fruit through it. */
class DisplayCase<out T>(first: T) {
    private val items = mutableListOf(first)
    fun add(item: @UnsafeVariance T) { items.add(item) }
    fun last(): T = items.last()
}

fun main() {
    // 1. A good use: the contains of List only compares its argument.
    val weights: List<Number> = listOf(180, 150)            // a List<Int> is a List<Number>
    println("contains(150): ${weights.contains(150)}, contains(2.5): ${weights.contains(2.5)}")
    println("setOf(42L).contains(42): ${setOf(42L).contains(42)}")

    // 2. A bad use: the add of DisplayCase keeps its argument.
    val apples: DisplayCase<Apple> = DisplayCase(Apple("Gala", 180))
    val anyFruit: DisplayCase<Fruit> = apples
    anyFruit.add(Lemon("Eureka", 120))                      // it compiles, because of the annotation
    try {
        val last: Apple = apples.last()
        println(last)
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message?.substringBefore(" (")}")
    }

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // println(listOf(180, 150).contains("180"))
}

// Wrong line 2: a display case with no annotation. Remove the slashes, predict the error, and run.
// class DisplayCase2<out T> { fun add(item: T) {} }

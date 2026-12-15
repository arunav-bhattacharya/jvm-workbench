package workbench.generics.l04.demo

/** The worked example of the lesson: a covariant machine that remembers the last item, and has a fallback. */
class Machine<out T>(items: List<T>) {
    private val queue = ArrayDeque(items)

    // Wrong move 1. Remove the two slashes, predict the error, then run.
    // var lastGiven: T? = null; private set
    private var last: T? = null                 // private: no check
    val lastServed: T? get() = last             // a val: T only comes out

    // Wrong move 2. Remove the two slashes, predict the error, then run.
    // fun nextOrElse(fallback: T): T = if (queue.isEmpty()) fallback else next()

    fun isEmpty(): Boolean = queue.isEmpty()
    fun next(): T {
        val item = queue.removeFirst()
        last = item
        return item
    }
}

/** An extension has a T of its own, so a parameter of type T is free. */
fun <T> Machine<T>.nextOr(fallback: T): T = if (isEmpty()) fallback else next()

fun main() {
    val apples: Machine<Apple> = Machine(listOf(Apple("Gala", 180)))
    val fruit: Machine<Fruit> = apples                  // compiles: Machine is declared out
    println("next: ${fruit.next().name}, last served: ${fruit.lastServed?.name}")
    println("nextOr on the empty machine: ${fruit.nextOr(Lemon("Eureka", 120)).name}")
    println("the apple machine is empty: ${apples.isEmpty()}")
}

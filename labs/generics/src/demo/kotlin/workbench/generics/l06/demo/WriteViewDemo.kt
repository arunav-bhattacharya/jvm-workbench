package workbench.generics.l06.demo

/** Puts [count] Gala apples into a crate. It only puts apples in, so it asks for an in-projection. */
fun restock(crate: MutableList<in Apple>, count: Int) {
    val first: Any? = crate.firstOrNull()             // a read compiles, and gives only an Any?
    println("first is $first")
    // val firstApple: Apple = crate[0]                // wrong line 1
    repeat(count) { crate.add(Apple("Gala", 180)) }   // an Apple goes in
}

fun main() {
    val apples = mutableListOf(Apple("Fuji", 150))
    val fruit = mutableListOf<Fruit>(Lemon("Eureka", 120))
    val anything = mutableListOf<Any>("a paper bag")
    restock(apples, 1)
    restock(fruit, 2)
    restock(anything, 2)
    println("apples = $apples, fruit = $fruit, anything = $anything")

    // Wrong line 2. A crate of lemons cannot take an apple.
    val lemons: MutableList<Lemon> = mutableListOf(Lemon("Eureka", 95))
    // restock(lemons, 1)
}

package workbench.generics.l06.demo

import java.util.Collections

/** Calls the JDK from Kotlin. The wildcards of Java are projections here. */
fun main() {
    val apples: MutableList<Apple> = mutableListOf(Apple("Gala", 180), Apple("Fuji", 150))
    val fruit: MutableList<Fruit> = mutableListOf(Lemon("Eureka", 120), Lemon("Eureka", 95), Lemon("Eureka", 90))

    Collections.copy(fruit, apples)                  // copy(List<? super T> dest, List<? extends T> src)
    println("after copy: $fruit")
    Collections.fill(fruit, Apple("Fuji", 150))      // fill(List<? super T> list, T obj)
    println("after fill: $fruit")

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // Collections.copy(apples, listOf("Gala"))

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // Collections.copy<Apple>(mutableListOf<Lemon>(), apples)
}

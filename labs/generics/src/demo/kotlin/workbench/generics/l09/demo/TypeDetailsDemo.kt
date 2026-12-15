package workbench.generics.l09.demo

import kotlin.reflect.typeOf

/** The parts of a KType: the star, and the in or out of each argument. No kotlin-reflect is necessary. */
fun main() {
    println("MutableList<Number>:     ${typeOf<MutableList<Number>>().arguments.single().variance}")
    println("MutableList<out Number>: ${typeOf<MutableList<out Number>>().arguments.single().variance}")
    println("List<*>:                 ${typeOf<List<*>>().arguments}")
    println("one key? ${typeOf<MutableList<Number>>() == typeOf<MutableList<out Number>>()}")
    println("List or MutableList? ${typeOf<List<String>>() == typeOf<MutableList<String>>()}, one class? ${List::class == MutableList::class}")
}

package workbench.generics.l11.demo

import kotlin.reflect.KClass

/** Who hears a delivery? The names are on the board under a class. */
val names: Map<KClass<*>, String> = mapOf(Apple::class to "sign-writer", Fruit::class to "stock-keeper")

/** The class, its superclasses and its interfaces, with Java reflection. */
fun kinds(type: Class<*>): Set<Class<*>> {
    val found = linkedSetOf(type)
    type.interfaces.forEach { found += kinds(it) }
    type.superclass?.let { found += kinds(it) }
    return found
}

fun main() {
    val item: Fruit = Apple("Gala", 180)
    println("the exact class: ${listOfNotNull(names[item::class])}")
    println("with the supertypes: ${kinds(item.javaClass).mapNotNull { names[it.kotlin] }}")
}

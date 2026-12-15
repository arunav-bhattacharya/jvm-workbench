package workbench.generics.l09.demo

import kotlin.reflect.KClass
import kotlin.reflect.KType
import kotlin.reflect.typeOf

/** A shelf of the shop. Shelf<Apple> and Shelf<Lemon> are two types with one class. */
class Shelf<out T>(private val items: List<T>) { override fun toString() = items.toString() }

/** typeOf keeps the type arguments of a reified T. T::class gives only the class. */
inline fun <reified T> keyOf(): KType = typeOf<T>()

fun main() {
    val apples = Shelf(listOf(Apple("Gala", 180)))
    val lemons = Shelf(listOf(Lemon("Eureka", 120)))

    // 1. The key is a class. The two shelves have one class, so the second card replaces the first.
    val byClass = HashMap<KClass<*>, Any>()
    byClass[apples::class] = apples
    byClass[lemons::class] = lemons
    println("by class: cards = ${byClass.size}, and Shelf gives ${byClass[Shelf::class]}")

    // 2. The key is a full type. Each shelf has its own card.
    val byType = HashMap<KType, Any>()
    byType[typeOf<Shelf<Apple>>()] = apples
    byType[typeOf<Shelf<Lemon>>()] = lemons
    println("by type: cards = ${byType.size}, and Shelf<Apple> gives ${byType[keyOf<Shelf<Apple>>()]}")

    // 3. The key must be the same type, with the same ? and the same arguments.
    println("Shelf<Apple>? gives ${byType[typeOf<Shelf<Apple>?>()]}, Shelf<Fruit> gives ${byType[typeOf<Shelf<Fruit>>()]}")
}

// Wrong line. Remove the slashes, predict the error, and run.
// fun <T> plainKeyOf(): KType = typeOf<T>()

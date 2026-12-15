package workbench.generics.l11.demo

import kotlin.reflect.KType
import kotlin.reflect.typeOf

/** The key of TypedKeysDemo, with out T. It compiles, and it is broken. */
data class LeakyKey<out T>(val name: String, val type: KType)
inline fun <reified T> leakyKey(name: String) = LeakyKey<T>(name, typeOf<T>())

class LeakyAttributes {
    private val values = HashMap<LeakyKey<*>, Any?>()
    operator fun <T> set(key: LeakyKey<T>, value: T) { values[key] = value }
    @Suppress("UNCHECKED_CAST")
    operator fun <T> get(key: LeakyKey<T>): T? = values[key] as T?
}

fun main() {
    val leaky = LeakyAttributes()
    val varieties = leakyKey<List<String>>("varieties")

    leaky[varieties] = 42                             // it compiles: T is Any here
    println("42 is in the place of the varieties")
    try {
        val first: String? = leaky[varieties]?.first()
        println(first)
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message?.substringBefore(" (")}")
    }
}

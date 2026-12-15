package workbench.generics.l11.demo

import kotlin.reflect.KType
import kotlin.reflect.typeOf

/** A key with a name and the full type of its value. It has no out: a Key<List<String>> is not a Key<Any>. */
data class Key<T>(val name: String, val type: KType)
inline fun <reified T> key(name: String) = Key<T>(name, typeOf<T>())

class Attributes {
    private val values = HashMap<Key<*>, Any?>()
    operator fun <T> set(key: Key<T>, value: T) { values[key] = value }
    @Suppress("UNCHECKED_CAST")                      // safe: only set(Key<T>, T) puts a value in
    operator fun <T> get(key: Key<T>): T? = values[key] as T?
}

val VARIETIES = key<List<String>>("varieties")
val TOTAL = key<Int>("total grams")
val EACH_WEIGHT = key<List<Int>>("weights")
val ONE_WEIGHT = key<Int>("weights")

fun main() {
    val attrs = Attributes()
    attrs[VARIETIES] = listOf("Gala", "Fuji")
    attrs[TOTAL] = 330
    val varieties: List<String>? = attrs[VARIETIES]    // the key gives the type: no cast here
    println("varieties = $varieties, total = ${attrs[TOTAL]} g")

    // Two keys with one name. The KType makes them different.
    attrs[EACH_WEIGHT] = listOf(180, 150)
    attrs[ONE_WEIGHT] = 330
    println("weights = ${attrs[EACH_WEIGHT]} and ${attrs[ONE_WEIGHT]}, equal keys? ${EACH_WEIGHT as Any == ONE_WEIGHT}")

    // Wrong line. Remove the slashes, predict the error, and run.
    // attrs[VARIETIES] = 42
}

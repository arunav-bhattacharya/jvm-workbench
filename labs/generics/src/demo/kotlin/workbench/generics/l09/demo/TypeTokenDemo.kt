package workbench.generics.l09.demo

import java.lang.reflect.ParameterizedType
import java.lang.reflect.Type
import kotlin.reflect.javaType
import kotlin.reflect.typeOf

/** A super type token. The anonymous subclass is a declaration, so its superclass keeps the type argument. */
abstract class TypeRef<T> {
    val type: Type = (javaClass.genericSuperclass as ParameterizedType).actualTypeArguments[0]
}

/** In a generic function with an ordinary T, the token holds the letter T. */
fun <T> listToken(): Type = object : TypeRef<MutableList<T>>() {}.type

@OptIn(ExperimentalStdlibApi::class)                  // KType.javaType needs the opt-in in Kotlin 2.4.21
fun main() {
    // 1. The token holds the full type.
    println("token:    ${object : TypeRef<MutableList<String>>() {}.type}")

    // 2. The limit: the letter T, and not String.
    println("in a generic function: ${listToken<String>()}")

    // 3. A Kotlin List is declared with out, and the token writes that as a wildcard.
    println("token:    ${object : TypeRef<Map<String, List<Int>>>() {}.type}")
    println("javaType: ${typeOf<Map<String, List<Int>>>().javaType}")

    // Wrong line. Remove the slashes, predict the error, and run.
    // println(TypeRef<String>().type)
}

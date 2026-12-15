package workbench.kotlin.l03.demo

import kotlin.properties.PropertyDelegateProvider
import kotlin.properties.ReadOnlyProperty

/** It finds a missing key at the first read of the property. */
class LateConfig(settings: Map<String, Any?>) {
    val printerHost: String by settings
    val timeoutMs: Long by settings
}

/** Checks the key and the type while the object is built. The delegate then only gives the value. */
inline fun <reified T> Map<String, Any?>.required(): PropertyDelegateProvider<Any?, ReadOnlyProperty<Any?, T>> =
    PropertyDelegateProvider { _, property ->
        require(property.name in this) { "missing key '${property.name}'" }
        val value = this[property.name]
        require(value is T) { "key '${property.name}' has the value $value, and not a ${T::class.simpleName}" }
        ReadOnlyProperty { _, _ -> value }
    }

class EarlyConfig(settings: Map<String, Any?>) {
    val printerHost: String by settings.required()
    val timeoutMs: Long by settings.required()
}

fun main() {
    val partial = mapOf("printerHost" to "laser-1.local")
    val late = LateConfig(partial)
    println("LateConfig is built")
    try { late.timeoutMs } catch (e: NoSuchElementException) { println("at the read:  ${e.message}") }

    try { EarlyConfig(partial) } catch (e: IllegalArgumentException) { println("at the build: ${e.message}") }
    try { EarlyConfig(partial + ("timeoutMs" to "2000")) } catch (e: IllegalArgumentException) { println("at the build: ${e.message}") }
    println(EarlyConfig(partial + ("timeoutMs" to 2_000L)).timeoutMs)
}

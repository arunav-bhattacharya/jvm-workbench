package workbench.startup.l03.demo

data class ParcelScanned(val parcelId: String, val depot: String, val weightGrams: Long)

/** Prints the metadata entry for an event class: its constructor and each method that reads a field. */
fun main() {
    val type = ParcelScanned::class.java
    println("type   ${type.name}")
    println("method <init> ${type.constructors.first().parameterTypes.map { it.name }}")
    type.declaredMethods.filter { it.parameterCount == 0 && !it.name.matches(Regex("toString|hashCode|component\\d")) }
        .map { it.name }.sorted().forEach { println("method $it []") }
}

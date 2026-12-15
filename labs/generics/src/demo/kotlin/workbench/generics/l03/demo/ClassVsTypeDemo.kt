package workbench.generics.l03.demo

/** A map that fixes one type argument of its superclass, and passes the other one on. */
class StringMap<V> : HashMap<String, V>()

/** Classes exist at run time. Types are what the compiler checks. They are not the same thing. */
fun main() {
    val varieties: MutableList<String> = mutableListOf("Gala")
    val weights: MutableList<Int> = mutableListOf(180)

    // the JVM sees one class for both lists
    println("same runtime class:  ${varieties.javaClass == weights.javaClass}  (${varieties.javaClass.name})")
    // Kotlin's List and MutableList are one JVM interface, java.util.List
    println("MutableList::class == List::class:  ${MutableList::class == List::class}")
    println("MutableList::class.java:  ${MutableList::class.java}")

    // String and String? are two types of one class
    val maybe: String? = varieties.firstOrNull()
    val sure: String = "Fuji"
    val widened: String? = sure       // String is a subtype of String?
    println("String? holds '$maybe', widened from String holds '$widened'")

    // a StringMap<Int> is a Map<String, Int>: the compiler follows the type arguments up
    val stock: Map<String, Int> = StringMap<Int>().apply { put("Gala", 12) }
    println("stock: $stock")

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // val narrowed: String = maybe
    // val k = String?::class
}

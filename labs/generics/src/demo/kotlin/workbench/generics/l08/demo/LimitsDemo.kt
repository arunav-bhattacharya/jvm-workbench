package workbench.generics.l08.demo

inline fun <reified T : Any> classOf(x: T) = x::class      // T : Any, so x is not null

fun main() {
    // 1. A reified T gives only the outer class. The String in List<String> is erased.
    val boxes: List<Any> = listOf(listOf(180, 150), listOf("Gala"), "Fuji")
    val nameLists = boxes.filterIsInstance<List<String>>()
    println("lists of names? $nameLists")
    try {
        val first: String = nameLists[0][0]
        println(first)
    } catch (e: ClassCastException) {
        println("ClassCastException at the read: ${e.message?.substringBefore(" (")}")
    }

    // 2. With the bound Any, x::class compiles.
    println("classOf(\"Gala\") = ${classOf("Gala").simpleName}")

    // Wrong line 2. Remove the slashes, predict the error, and run.
    val maybe: String? = boxes.firstOrNull { it == "Fuji" } as String?
    println("maybe = $maybe")
    // println(classOf(maybe))
}

// Wrong line 1. Remove the slashes, predict the error, and run.
// inline fun <reified T> klassOf(x: T) = x::class

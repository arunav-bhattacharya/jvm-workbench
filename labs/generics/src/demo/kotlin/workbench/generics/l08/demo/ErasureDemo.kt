package workbench.generics.l08.demo

fun main() {
    // 1. Two types in the code, and one class when the program runs.
    val varieties = ArrayList<String>()
    val weights = ArrayList<Int>()
    println("same class: ${varieties.javaClass == weights.javaClass} (${varieties.javaClass.name})")

    // 2. The cast passes, because it checks only the class.
    @Suppress("UNCHECKED_CAST")
    val names = listOf(180, 150) as Any as List<String>
    println("the cast passed, size = ${names.size}")

    // 3. The error comes here, where the code needs a String.
    try {
        val first: String = names[0]
        println(first)
    } catch (e: ClassCastException) {
        println("ClassCastException at the read: ${e.message?.substringBefore(" (")}")
    }

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // println((varieties as Any) is List<String>)
}

// fun <T> isErased(x: Any): Boolean = x is T        // wrong line 2
// fun <T> make(): T = T()                           // wrong line 3

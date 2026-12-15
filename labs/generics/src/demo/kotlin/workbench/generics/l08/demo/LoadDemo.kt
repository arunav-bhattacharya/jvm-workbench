package workbench.generics.l08.demo

/** A small text reader. As many Java libraries do, it takes a Class object. */
object TextReader {
    fun <T : Any> read(text: String, type: Class<T>): T = when (type) {
        Apple::class.java -> type.cast(Apple(text.substringBefore(" "), text.substringAfter(" ").toInt()))
        Lemon::class.java -> type.cast(Lemon(text.substringBefore(" "), text.substringAfter(" ").toInt()))
        List::class.java -> type.cast(text.split("; "))          // it does not know the element type: each item is a String
        else -> throw IllegalArgumentException("no reader for ${type.simpleName}")
    }
}

// The first draft. Remove the slashes, predict the error, and run.
// fun <T : Any> loadPlain(text: String): T = TextReader.read(text, T::class.java)

/** Version 1: the class is an argument. Kotlin and Java can call it. */
fun <T : Any> load(text: String, type: Class<T>): T = TextReader.read(text, type)

/** Version 2: the short form for Kotlin. */
inline fun <reified T : Any> load(text: String): T = load(text, T::class.java)

fun main() {
    println("load(text, Apple::class.java) = ${load("Gala 180", Apple::class.java)}")
    val lemon: Lemon = load("Eureka 120")
    println("lemon = $lemon, ${lemon.grams} g")

    val apples = load<List<Apple>>("Gala 180; Fuji 150")         // it compiles, and T::class.java is List
    println("apples has ${apples.size} items")
    try {
        for (a: Apple in apples) println(a)
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message?.substringBefore(" (")}")
    }
}

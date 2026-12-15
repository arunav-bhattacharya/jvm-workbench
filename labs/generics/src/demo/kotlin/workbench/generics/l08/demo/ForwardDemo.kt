package workbench.generics.l08.demo

// Way 1: the caller is inline with a reified T too.
inline fun <reified T> countOf(items: List<*>): Int = items.count { it.isA<T>() }

// Way 2: the caller has an ordinary T, and takes the class as an argument.
fun <T : Any> countOf(items: List<*>, type: Class<T>): Int = items.count { type.isInstance(it) }

fun main() {
    val delivery = listOf(Apple("Gala", 180), "a paper bag", Lemon("Eureka", 120), Apple("Fuji", 150))
    println("countOf<Apple>(delivery) = ${countOf<Apple>(delivery)}")
    println("countOf(delivery, Lemon::class.java) = ${countOf(delivery, Lemon::class.java)}")

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // println(countOf<Nothing>(delivery))
}

// Remove the slashes of one line at a time, predict the error, and run.
// fun <T> countPlain(items: List<*>): Int = items.count { it.isA<T>() }                           // wrong line 1
private val log = ArrayList<String>()
// inline fun <reified T : Any> countAndLog(items: List<*>): Int { log += nameOf<T>(); return 0 }  // wrong line 3

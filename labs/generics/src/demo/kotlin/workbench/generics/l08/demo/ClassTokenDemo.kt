package workbench.generics.l08.demo

/** The standard item of the shop for each class. */
private val defaults: Map<Class<*>, Any> = mapOf(
    Apple::class.java to Apple("Gala", 180),
    Lemon::class.java to Lemon("Eureka", 120),
    String::class.java to "",
    Int::class.java to 0,                                  // the key is the class `int`
)

/** The core takes a Class object. Java can call it. */
fun <T : Any> defaultOf(type: Class<T>): T =
    type.cast(defaults[type] ?: throw IllegalArgumentException("no default for ${type.simpleName}"))

/** The wrapper for Kotlin: the compiler puts the class of the call in the place of T. */
inline fun <reified T : Any> defaultOf(): T = defaultOf(T::class.java)

/** A reified function with no Class version next to it. */
inline fun <reified T : Any> labelOf(): String = "box of ${T::class.java.simpleName}"

fun main() {
    val apple: Apple = defaultOf()                         // T comes from the type of the variable
    val lemon = defaultOf<Lemon>()
    val blank = defaultOf(String::class.java)              // the Java form of the call
    println("apple = $apple, lemon = $lemon, blank = '$blank', ${labelOf<Lemon>()}")

    println("Int::class.java = ${Int::class.java}, javaObjectType = ${Int::class.javaObjectType}")
    try {
        println("defaultOf<Int>() = ${defaultOf<Int>()}")
    } catch (e: IllegalArgumentException) {
        println("IllegalArgumentException: ${e.message}")
    }
}

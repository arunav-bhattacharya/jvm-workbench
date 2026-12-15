package workbench.generics.l01.demo

/** One class with one blank, T. Each use fills the blank with a real type. */
class Box<T>(var value: T) {
    /** Puts [newValue] in and returns the old value. Both have type T. */
    fun replace(newValue: T): T {
        val old = value
        value = newValue
        return old
    }
}

fun main() {
    val variety = Box("Gala")          // Box<String>
    val count = Box(12)                // Box<Int>
    val old = variety.replace("Fuji")
    println("variety was $old, now ${variety.value}")
    println("count was ${count.replace(30)}, now ${count.value}")
    // the compiler sees two types, and the JVM runs one class
    println("at run time: variety is a ${variety.javaClass.simpleName}, count is a ${count.javaClass.simpleName}")

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // count.replace("Fuji")
    // val wrong: Box<String> = Box(42)
}

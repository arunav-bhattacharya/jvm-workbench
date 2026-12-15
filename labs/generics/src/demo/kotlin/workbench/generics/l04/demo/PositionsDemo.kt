package workbench.generics.l04.demo

/** Which members can use T in a class with `out T`? Remove the slashes of ONE numbered line at a time, and run. */
interface Producer<out T> {
    fun produce(): T                         // a return type: an out-position
    val latest: T                            // a val: an out-position
    // fun consume(item: T)                  // 1
    // var current: T                        // 2
}

class Holder<out T>(val item: T, plain: T, private var hidden: T) {   // all three compile
    private fun replace(t: T) { hidden = t }                            // private: no check
    fun first(): T = item
    fun <R> map(f: (T) -> R): R = f(item)                               // T is the input of a parameter: it comes out
    fun holds(t: @UnsafeVariance T): Boolean = item == t                // the check is off for this one position
    // protected fun keep(t: T) {}                                     // 3
    // fun replay(): (T) -> Unit = {}                                  // 5
    // fun copyFrom(o: Holder<@UnsafeVariance T>) { hidden = o.hidden }   // 6
}

// class Mutable<out T>(var item: T)                                    // 4

fun main() {
    val h: Holder<Any> = Holder("Gala", "x", "y")
    println("Holder<String> used as Holder<Any>: ${h.first()}")
    println("map: ${h.map { it.toString().length }}, holds(42): ${h.holds(42)}")
}

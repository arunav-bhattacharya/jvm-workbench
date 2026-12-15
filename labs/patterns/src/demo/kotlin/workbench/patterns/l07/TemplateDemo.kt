package workbench.patterns.l07

// Template Method: the base class has the steps, and a subclass fills the blank. The standard library does it in AbstractList.

abstract class CourierCall<T> {
    fun execute(): T {                                // final by default: no subclass can change the steps
        println("  start ${name()}")
        try {
            return doCall()                           // the blank
        } finally {
            println("  end   ${name()}")
        }
    }
    protected abstract fun name(): String             // hook 1
    protected abstract fun doCall(): T                // hook 2
}

class Book : CourierCall<String>() {
    override fun name() = "book"
    override fun doCall() = "PP-1250"
}

class Cancel : CourierCall<String>() {
    override fun name() = "cancel"
    override fun doCall(): String = throw IllegalStateException("line busy")
}

/** Two hooks, and AbstractList gives the other methods of List. */
class Couriers : AbstractList<String>() {
    private val names = arrayOf("Pedal Post", "Big Blue Vans", "Kestrel")
    override fun get(index: Int) = names[index]
    override val size get() = names.size
}

fun main() {
    println("result: ${Book().execute()}")
    try {
        Cancel().execute()
    } catch (e: IllegalStateException) {
        println("error:  ${e.message}")
    }
    val couriers: List<String> = Couriers()
    println("$couriers  Kestrel at ${couriers.indexOf("Kestrel")}  reversed ${couriers.asReversed()}")
}

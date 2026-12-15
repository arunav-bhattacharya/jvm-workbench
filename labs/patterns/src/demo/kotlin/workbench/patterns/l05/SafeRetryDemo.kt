package workbench.patterns.l05

import java.lang.reflect.InvocationTargetException
import java.lang.reflect.Method
import java.lang.reflect.Proxy

// A retry repeats an order too. The warehouse takes each order, and its first answer does not arrive.

@Retention(AnnotationRetention.RUNTIME)            // the handler reads the mark while the program runs
@Target(AnnotationTarget.FUNCTION)
annotation class SafeToRepeat

interface OrderLine {
    fun place(item: String): String                // no mark: one attempt
    @SafeToRepeat fun status(item: String): String // a read: you can repeat it
}

class Warehouse : OrderLine {
    val orders = mutableListOf<String>()
    override fun place(item: String): String {
        orders += item                             // the order is in
        check(orders.size != 1) { "no answer" }
        return "order ${orders.size}"
    }
    override fun status(item: String) = if (item in orders) "ordered" else "unknown"
}

// the last step: the caller gives each order a number, and the warehouse keeps its answer for that number
interface NumberedLine { @SafeToRepeat fun place(number: String, item: String): String }

class RememberingWarehouse : NumberedLine {
    val orders = mutableMapOf<String, String>()
    var calls = 0
        private set
    override fun place(number: String, item: String): String {
        orders.putIfAbsent(number, item)           // a number that it knows is not a new order
        check(++calls != 1) { "no answer" }
        return "order $number"
    }
}

inline fun <reified T : Any> retrying(target: T, max: Int, crossinline mayRepeat: (Method) -> Boolean): T =
    Proxy.newProxyInstance(T::class.java.classLoader, arrayOf(T::class.java)) { _, method, args ->
        val attempts = if (mayRepeat(method)) max else 1
        var last: Throwable? = null
        repeat(attempts) {
            try {
                return@newProxyInstance method.invoke(target, *(args ?: emptyArray()))
            } catch (e: InvocationTargetException) {
                last = e.cause
            }
        }
        throw last!!
    } as T

fun main() {
    val first = Warehouse()
    val answer = retrying<OrderLine>(first, 3) { true }.place("rye bread")
    println("repeat each method:  $answer, the warehouse has ${first.orders}")

    val second = Warehouse()
    val line = retrying<OrderLine>(second, 3) { it.isAnnotationPresent(SafeToRepeat::class.java) }
    try {
        line.place("rye bread")
    } catch (e: IllegalStateException) {
        println("repeat with a mark:  ${e.message}, the warehouse has ${second.orders}, status: ${line.status("rye bread")}")
    }

    val third = RememberingWarehouse()
    val numbered = retrying<NumberedLine>(third, 3) { it.isAnnotationPresent(SafeToRepeat::class.java) }
    println("with an order number: ${numbered.place("7781", "rye bread")} after ${third.calls} calls, the warehouse has ${third.orders}")
}

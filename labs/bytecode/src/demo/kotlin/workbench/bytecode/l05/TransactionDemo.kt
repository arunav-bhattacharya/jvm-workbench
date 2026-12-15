package workbench.bytecode.l05

import java.lang.reflect.Method
import java.util.concurrent.Callable
import net.bytebuddy.ByteBuddy
import net.bytebuddy.implementation.MethodDelegation
import net.bytebuddy.implementation.bind.annotation.AllArguments
import net.bytebuddy.implementation.bind.annotation.Origin
import net.bytebuddy.implementation.bind.annotation.RuntimeType
import net.bytebuddy.implementation.bind.annotation.SuperCall
import net.bytebuddy.matcher.ElementMatchers.isDeclaredBy

annotation class KTransactional

open class KTicketDesk {
    @KTransactional
    open fun book(seat: String) = println("    book $seat")

    open fun bookAll(seats: List<String>) { for (s in seats) this.book(s) }     // no annotation
}

private fun around(m: Method, body: Callable<*>): Any? {
    if (!m.isAnnotationPresent(KTransactional::class.java)) return body.call()
    println("  begin")
    return body.call().also { println("  commit") }
}

class KProxyIsTheObject {
    @RuntimeType
    fun intercept(@Origin m: Method, @SuperCall original: Callable<*>): Any? = around(m, original)
}

class KProxyForwards(private val target: Any) {
    @RuntimeType
    fun intercept(@Origin m: Method, @AllArguments args: Array<Any?>): Any? = around(m) { m.invoke(target, *args) }
}

private fun proxy(interceptor: Any): KTicketDesk =
    ByteBuddy().subclass(KTicketDesk::class.java)
        .method(isDeclaredBy(KTicketDesk::class.java))
        .intercept(MethodDelegation.withDefaultConfiguration().filter { it.name == "intercept" }.to(interceptor))
        .make().load(KTicketDesk::class.java.classLoader).loaded
        .getDeclaredConstructor().newInstance()

/** One class with an annotation, in the two models. No framework: the demo prints "begin" and "commit" itself. */
fun main() {
    val forwards = proxy(KProxyForwards(KTicketDesk()))
    println("the proxy forwards, book:")
    forwards.book("A1")
    println("the proxy forwards, bookAll:")
    forwards.bookAll(listOf("B1", "B2"))
    println("the proxy is the object, bookAll:")
    proxy(KProxyIsTheObject()).bookAll(listOf("B1", "B2"))
}

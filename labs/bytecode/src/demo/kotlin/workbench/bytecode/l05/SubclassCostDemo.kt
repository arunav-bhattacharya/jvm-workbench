package workbench.bytecode.l05

import java.lang.reflect.Method
import java.util.concurrent.Callable
import net.bytebuddy.ByteBuddy
import net.bytebuddy.implementation.MethodDelegation
import net.bytebuddy.implementation.bind.annotation.AllArguments
import net.bytebuddy.implementation.bind.annotation.Origin
import net.bytebuddy.implementation.bind.annotation.RuntimeType
import net.bytebuddy.implementation.bind.annotation.SuperCall
import net.bytebuddy.matcher.ElementMatchers.named

open class KSeatsToAdd { open fun add(a: Int, b: Int) = a + b }

class KOnTheObject {
    @RuntimeType
    fun intercept(@SuperCall original: Callable<*>): Any? = original.call()
}

class KForwardingAdd(private val target: Any) {
    @RuntimeType
    fun intercept(@Origin m: Method, @AllArguments args: Array<Any?>): Any? = m.invoke(target, *args)
}

private const val CALLS = 20_000_000
private var sum = 0                                                  // the results go here, so the JIT keeps the calls

private fun proxy(name: String, interceptor: Any): KSeatsToAdd {
    val start = System.nanoTime()
    val s = ByteBuddy().subclass(KSeatsToAdd::class.java).method(named("add"))
        .intercept(MethodDelegation.withDefaultConfiguration().filter { it.name == "intercept" }.to(interceptor))
        .make().load(KSeatsToAdd::class.java.classLoader).loaded.getDeclaredConstructor().newInstance()
    println("%s: %,d microseconds for the class".format(name, (System.nanoTime() - start) / 1000))
    return s
}

/** Runs the work five times, and prints the fastest run. */
private inline fun measure(name: String, work: (Int) -> Int) {
    var best = Double.MAX_VALUE
    repeat(5) {
        val start = System.nanoTime()
        var s = 0
        for (i in 0 until CALLS) s += work(i)
        best = minOf(best, (System.nanoTime() - start) / CALLS.toDouble())
        sum += s
    }
    println("%-22s %5.1f ns for each call".format(name, best))
}

/** The price of a generated subclass, and of a call through it. A rough measure: JMH is the correct tool. */
fun main() {
    val real = KSeatsToAdd()
    val onObject = proxy("the first subclass", KOnTheObject())
    val forwards = proxy("the second subclass", KForwardingAdd(real))
    measure("direct call") { real.add(it, 4) }
    measure("the proxy is the object") { onObject.add(it, 4) }
    measure("the proxy forwards") { forwards.add(it, 4) }
}

package workbench.bytecode.l04

import java.lang.reflect.InvocationHandler
import java.lang.reflect.Proxy
import java.lang.reflect.UndeclaredThrowableException

interface KCostumes {
    fun costumes(role: String): Int
}

class KHandProxy(private val h: InvocationHandler) : KCostumes {
    override fun costumes(role: String): Int =
        try {
            h.invoke(this, COSTUMES, arrayOf(role)) as Int                // 2. pack, ask, unpack
        } catch (e: RuntimeException) {
            throw e                                                       // 3. unchecked: no change
        } catch (e: Error) {
            throw e
        } catch (t: Throwable) {
            throw UndeclaredThrowableException(t)                         // 4. checked: put in a wrapper
        }

    companion object {
        private val COSTUMES = KCostumes::class.java.getMethod("costumes", String::class.java)   // 1. one time
    }
}

/** One stand-in written by hand, and one that the JDK writes. The two send each call to the same handler. */
fun main() {
    val h = InvocationHandler { _, method, a ->
        println("  handler: ${method.name}${a.contentToString()}")
        3
    }
    val byHand = KHandProxy(h)
    val byJdk = Proxy.newProxyInstance(
        KCostumes::class.java.classLoader, arrayOf(KCostumes::class.java), h) as KCostumes
    for (w in listOf(byHand, byJdk)) {
        println(w.javaClass.name)
        println("  answer: ${w.costumes("Hamlet")}")
    }
}

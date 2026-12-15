package workbench.bytecode.l04

import java.io.IOException
import java.lang.reflect.InvocationHandler
import java.lang.reflect.InvocationTargetException
import java.lang.reflect.Proxy

interface KLateStore {
    @Throws(IOException::class)
    fun fetch(prop: String): String        // declares IOException in the class file
    fun search(prop: String): String       // declares nothing
    fun count(prop: String): Int
}

class RealKLateStore : KLateStore {
    override fun fetch(prop: String): String = throw IOException("the store is late")
    override fun search(prop: String): String = throw IOException("the store is late")   // Kotlin permits this
    override fun count(prop: String) = 2
}

private fun proxy(h: InvocationHandler) =
    Proxy.newProxyInstance(KLateStore::class.java.classLoader, arrayOf(KLateStore::class.java), h) as KLateStore

private fun show(name: String, call: () -> Any?) {
    println(name)
    try {
        println("  ${call()}")
    } catch (t: Throwable) {
        generateSequence(t) { it.cause }.forEach { println("  ${it.javaClass.simpleName}") }
    }
}

/** The same failure through different handlers, and two wrong answers. What does the caller get? */
fun main() {
    val store = RealKLateStore()
    val careless = proxy { _, m, a -> m.invoke(store, *a) }
    val careful = proxy { _, m, a ->
        try {
            m.invoke(store, *a)
        } catch (e: InvocationTargetException) {
            throw e.cause!!
        }
    }
    show("1. no unwrapping, fetch") { careless.fetch("crown") }
    show("2. cause, fetch with @Throws") { careful.fetch("crown") }
    show("3. cause, search with no @Throws") { careful.search("crown") }
    show("4. the handler gives null for an Int") { proxy { _, _, _ -> null }.count("crown") }
    show("5. the handler gives a text for an Int") { proxy { _, _, _ -> "two" }.count("crown") }
}

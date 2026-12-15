package workbench.bytecode.l04

import java.lang.reflect.InvocationHandler
import java.lang.reflect.Proxy

interface KBookingDesk {
    fun hold(show: String, guest: String): String
    fun confirm(holdId: String): String
    fun holdAndConfirm(show: String, guest: String): String = confirm(hold(show, guest))
}

/** A fake seat desk for a test: no class implements the interface, the handler gives the answers. */
fun fakeDesk(answers: Map<String, Any>, calls: MutableList<String>): KBookingDesk =
    Proxy.newProxyInstance(KBookingDesk::class.java.classLoader, arrayOf(KBookingDesk::class.java)) { proxy, m, args ->
        val a = args ?: emptyArray()
        when {
            m.declaringClass == Any::class.java -> when (m.name) {             // 1. the three Object methods
                "equals" -> proxy === a[0]
                "hashCode" -> System.identityHashCode(proxy)
                else -> "FakeDesk${answers.keys}"
            }
            m.isDefault -> InvocationHandler.invokeDefault(proxy, m, *a)       // 2. the body of the interface
            else -> {                                                          // 3. write it down, and answer
                calls += m.name + a.contentToString()
                answers[m.name] ?: throw UnsupportedOperationException(m.name)
            }
        }
    } as KBookingDesk

fun main() {
    val calls = mutableListOf<String>()
    val desk = fakeDesk(mapOf("hold" to "hold-hamlet", "confirm" to "confirmed hold-hamlet"), calls)
    println(desk.holdAndConfirm("Hamlet", "ana"))
    println(calls)

    val wrong = fakeDesk(mapOf("hold" to 12), mutableListOf())
    try {
        println(wrong.hold("Hamlet", "ana"))
    } catch (e: ClassCastException) {
        println("ClassCastException in ${e.stackTrace[0].className}")
    }
    try {
        wrong.confirm("hold-hamlet")
    } catch (e: UnsupportedOperationException) {
        println("no answer for: ${e.message}")
    }
}

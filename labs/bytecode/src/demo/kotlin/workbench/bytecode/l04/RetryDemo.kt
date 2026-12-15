package workbench.bytecode.l04

import java.lang.reflect.InvocationHandler
import java.lang.reflect.InvocationTargetException
import java.lang.reflect.Proxy

interface KSeatDesk {
    fun hold(guest: String): String
    fun confirm(holdId: String): String
    fun holdAndConfirm(guest: String): String = confirm(hold(guest))      // two calls on `this`
}

/** Writes down each call. The first confirm fails. */
class RealKDesk : KSeatDesk {
    val calls = mutableListOf<String>()
    override fun hold(guest: String): String { calls += "hold"; return "H${calls.size}" }
    override fun confirm(holdId: String): String {
        calls += "confirm $holdId"
        check(calls.count { it.startsWith("confirm") } > 1) { "no answer" }
        return "confirmed $holdId"
    }
}

fun retrying(target: KSeatDesk, useInvokeDefault: Boolean): KSeatDesk {
    val h = InvocationHandler { proxy, m, args ->
        if (useInvokeDefault && m.isDefault) return@InvocationHandler InvocationHandler.invokeDefault(proxy, m, *args)
        try {
            m.invoke(target, *args)
        } catch (first: InvocationTargetException) {
            try {
                m.invoke(target, *args)
            } catch (second: InvocationTargetException) {
                throw second.cause!!
            }
        }
    }
    return Proxy.newProxyInstance(KSeatDesk::class.java.classLoader, arrayOf(KSeatDesk::class.java), h) as KSeatDesk
}

/** A retry around a default method: the full method again, or only the call that failed. */
fun main() {
    for (useInvokeDefault in listOf(false, true)) {
        val desk = RealKDesk()
        val answer = retrying(desk, useInvokeDefault).holdAndConfirm("ana")
        println((if (useInvokeDefault) "invokeDefault: " else "the full method again: ") + answer)
        println("  the desk saw ${desk.calls}")
    }
}

package workbench.bytecode.l05

import java.lang.reflect.Method
import java.util.concurrent.Callable
import net.bytebuddy.ByteBuddy
import net.bytebuddy.implementation.MethodDelegation
import net.bytebuddy.implementation.bind.annotation.Origin
import net.bytebuddy.implementation.bind.annotation.RuntimeType
import net.bytebuddy.implementation.bind.annotation.SuperCall
import net.bytebuddy.matcher.ElementMatchers.isDeclaredBy

private val seen = mutableListOf<String>()

open class KLightDesk {
    open fun openCue() {}
    protected open fun protectedCue() {}
    internal open fun internalCue() {}
    private fun privateCue() {}
    fun plainCue() {}                                   // no `open`, so final

    open fun all() { openCue(); protectedCue(); internalCue(); privateCue(); plainCue() }
}

class KFinalDesk { fun cue() {} }                       // no `open` on the class
data class KDeskCue(val name: String)

class KWatcher {
    @RuntimeType
    fun intercept(@Origin m: Method, @SuperCall original: Callable<*>): Any? {
        seen += m.name
        return original.call()
    }
}

/** Which methods of a class can a generated subclass take over? */
fun main() {
    val sub = ByteBuddy().subclass(KLightDesk::class.java)
        .method(isDeclaredBy(KLightDesk::class.java))   // ask for each method of the class
        .intercept(MethodDelegation.withDefaultConfiguration().filter { it.name == "intercept" }.to(KWatcher()))
        .make().load(KLightDesk::class.java.classLoader).loaded
    sub.getDeclaredConstructor().newInstance().all()
    println("the interceptor saw $seen")

    for (type in listOf(KFinalDesk::class.java, KDeskCue::class.java)) {
        try {
            ByteBuddy().subclass(type).make()
        } catch (e: IllegalArgumentException) {
            println("${type.simpleName}: ${e.message}")
        }
    }
}

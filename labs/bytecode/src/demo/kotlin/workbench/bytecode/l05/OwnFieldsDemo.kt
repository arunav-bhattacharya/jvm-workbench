package workbench.bytecode.l05

import java.lang.reflect.Constructor
import java.lang.reflect.InvocationTargetException
import java.lang.reflect.Method
import net.bytebuddy.ByteBuddy
import net.bytebuddy.implementation.MethodDelegation
import net.bytebuddy.implementation.bind.annotation.AllArguments
import net.bytebuddy.implementation.bind.annotation.Origin
import net.bytebuddy.implementation.bind.annotation.RuntimeType
import net.bytebuddy.matcher.ElementMatchers.isDeclaredBy

class KSeatStore {
    fun save(seat: String) = println("  saved $seat")
}

open class KBookings(private val store: KSeatStore) {
    init { println("the constructor runs") }

    open fun book(seat: String) = store.save(seat)
    fun bookFinal(seat: String) = store.save(seat)           // no `open`: no subclass can override this
}

class KFieldForwarding(private val target: Any) {
    @RuntimeType
    fun intercept(@Origin m: Method, @AllArguments args: Array<Any?>): Any? {
        println("  begin")
        try {
            return m.invoke(target, *args)
        } catch (e: InvocationTargetException) {
            throw e.cause!!
        }
    }
}

/** An object of the type, and no constructor of the type runs. Serialization uses the same factory of the JDK. */
fun <T> withoutConstructor(type: Class<T>): T {
    val f = Class.forName("sun.reflect.ReflectionFactory")
    val c = f.getMethod("newConstructorForSerialization", Class::class.java, Constructor::class.java)
        .invoke(f.getMethod("getReflectionFactory").invoke(null), type, Any::class.java.getDeclaredConstructor()) as Constructor<*>
    return type.cast(c.newInstance())
}

/** A forwarding proxy is a second object. The demo makes it with no constructor, as Spring does for a class. */
fun main() {
    val target = KBookings(KSeatStore())
    val type = ByteBuddy().subclass(KBookings::class.java)
        .method(isDeclaredBy(KBookings::class.java))
        .intercept(MethodDelegation.withDefaultConfiguration().filter { it.name == "intercept" }.to(KFieldForwarding(target)))
        .make().load(KBookings::class.java.classLoader).loaded
    val proxy = withoutConstructor(type)

    println("book:")
    proxy.book("B12")
    println("bookFinal:")
    try {
        proxy.bookFinal("B13")
    } catch (e: NullPointerException) {
        println("  NullPointerException: ${e.message}")
    }
}

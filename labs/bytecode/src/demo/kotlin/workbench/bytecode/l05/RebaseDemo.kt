package workbench.bytecode.l05

import net.bytebuddy.ByteBuddy
import net.bytebuddy.dynamic.DynamicType
import net.bytebuddy.implementation.FixedValue
import net.bytebuddy.matcher.ElementMatchers.named

open class KStageClock {
    open fun now() = "19:30"
}

private fun show(way: String, builder: DynamicType.Builder<*>) {
    val c = builder.name("workbench.bytecode.l05.K$way")                   // a new name, so both classes can be loaded
        .method(named("now")).intercept(FixedValue.value("noon"))
        .make().load(KStageClock::class.java.classLoader).loaded
    println("$way: extends ${c.superclass.simpleName}, methods ${c.declaredMethods.map { it.name }.sorted()}")
}

/** Three ways to change `now`: a subclass, a rebase and a redefinition. */
fun main() {
    show("Subclass", ByteBuddy().subclass(KStageClock::class.java))        // the old body is in the parent class
    show("Rebase", ByteBuddy().rebase(KStageClock::class.java))            // the old body gets a new private name
    show("Redefine", ByteBuddy().redefine(KStageClock::class.java))        // the old body is gone
}

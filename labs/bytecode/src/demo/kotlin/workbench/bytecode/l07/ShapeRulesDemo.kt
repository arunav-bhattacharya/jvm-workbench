package workbench.bytecode.l07

import net.bytebuddy.ByteBuddy
import net.bytebuddy.agent.ByteBuddyAgent
import net.bytebuddy.agent.builder.AgentBuilder
import net.bytebuddy.implementation.FixedValue
import net.bytebuddy.matcher.ElementMatchers.named
import java.lang.instrument.ClassDefinition
import java.lang.instrument.Instrumentation
import java.lang.reflect.Modifier

class KShapeClock {
    init { created++ }
    fun now() = "tick"

    companion object {
        @JvmField var created = 0
        init { println("  the static initializer runs") }
    }
}

class KNewClock

/** Gives a loaded class a new method body, a new field and a new method. Then adds a field to a class that is not loaded yet. */
fun main() {
    val inst = ByteBuddyAgent.install()
    val clock = KShapeClock()
    println("at the start:  ${clock.now()}, created ${KShapeClock.created}")

    tryIt(inst, "new body", ByteBuddy().redefine(KShapeClock::class.java)
        .method(named("now")).intercept(FixedValue.value("tock")).make().bytes)
    println("               ${clock.now()}, created ${KShapeClock.created}")

    tryIt(inst, "new field", ByteBuddy().redefine(KShapeClock::class.java)
        .defineField("calls", Long::class.java, Modifier.PRIVATE).make().bytes)
    tryIt(inst, "new method", ByteBuddy().redefine(KShapeClock::class.java)
        .defineMethod("later", String::class.java, Modifier.PUBLIC).intercept(FixedValue.value("later")).make().bytes)
    println("at the end:    ${clock.now()}, created ${KShapeClock.created}")

    AgentBuilder.Default()                                           // KNewClock is not loaded yet
        .type(named("workbench.bytecode.l07.KNewClock"))
        .transform { b, _, _, _, _ -> b.defineField("calls", Long::class.java, Modifier.PUBLIC) }
        .installOn(inst)
    println("KNewClock:     ${KNewClock::class.java.declaredFields.toList()}")
}

private fun tryIt(inst: Instrumentation, what: String, bytes: ByteArray) {
    try {
        inst.redefineClasses(ClassDefinition(KShapeClock::class.java, bytes))
        println("$what: accepted")
    } catch (e: UnsupportedOperationException) {
        println("$what: ${e.message}")
    }
}

package workbench.bytecode.l07

import net.bytebuddy.ByteBuddy
import net.bytebuddy.agent.ByteBuddyAgent
import net.bytebuddy.implementation.FixedValue
import net.bytebuddy.matcher.ElementMatchers.named
import java.lang.instrument.ClassDefinition
import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

class KSeatMap {
    val inside = CountDownLatch(1)
    val go = CountDownLatch(1)

    fun reserve(): String {
        inside.countDown()
        go.await()                                  // the thread waits here while the class changes
        return "old body"
    }
}

/** Changes the body of a method while a thread is in the middle of it. */
fun main() {
    val inst = ByteBuddyAgent.install()
    val map = KSeatMap()
    val ana = thread(name = "ana") {
        println("ana, first call:  ${map.reserve()}")
        println("ana, second call: ${map.reserve()}")
    }
    map.inside.await()                              // ana is in the middle of reserve()

    val bytes = ByteBuddy().redefine(KSeatMap::class.java)
        .method(named("reserve")).intercept(FixedValue.value("new body")).make().bytes
    inst.redefineClasses(ClassDefinition(KSeatMap::class.java, bytes))
    println("main: the class has its new body")
    map.go.countDown()
    ana.join()
}

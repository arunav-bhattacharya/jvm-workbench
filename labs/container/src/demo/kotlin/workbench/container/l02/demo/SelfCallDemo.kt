package workbench.container.l02.demo

import workbench.container.l02.Container
import workbench.container.l02.Retry
import workbench.container.l02.Timed

// close calls this.verify. Do the interceptors of verify run? One class with no interface, and one with an interface.
object Counts {
    var close = 0
    var verify = 0
    var verifyFails = false

    fun check() {
        verify++
        if (verifyFails) throw IllegalStateException("bad night")
    }
}

open class KCloser {                                                      // gets a subclass, so each method is open
    @Timed @Retry(attempts = 3, on = [IllegalStateException::class])
    open fun close() { Counts.close++; this.verify() }

    @Timed @Retry(attempts = 3, on = [IllegalStateException::class])
    open fun verify() = Counts.check()
}

interface KDesk {
    @Timed @Retry(attempts = 3, on = [IllegalStateException::class])
    fun close()

    @Timed @Retry(attempts = 3, on = [IllegalStateException::class])
    fun verify()
}

class KDeskCloser : KDesk {                                               // gets a JDK proxy in front of it
    override fun close() { Counts.close++; this.verify() }
    override fun verify() = Counts.check()
}

fun main() {
    val subclass = Container(listOf(KCloser::class.java))
    val jdkProxy = Container(listOf(KDeskCloser::class.java))
    for (fails in listOf(false, true)) {
        println(if (fails) "verify always fails:" else "verify works:")
        Counts.verifyFails = fails
        run("subclass ", subclass) { subclass.get(KCloser::class.java).close() }
        run("JDK proxy", jdkProxy) { jdkProxy.get(KDesk::class.java).close() }
    }
}

private fun run(name: String, c: Container, call: () -> Unit) {
    Counts.close = 0
    Counts.verify = 0
    val before = c.callLog().names().size
    val end = try { call(); "returned" } catch (e: IllegalStateException) { "threw ${e.message}" }
    println("  $name  close ran ${Counts.close} times, verify ran ${Counts.verify} times, $end, timed ${c.callLog().names().drop(before)}")
}

package workbench.container.l02.demo

import workbench.container.l02.Container
import workbench.container.l02.ContainerException
import workbench.container.l02.Interception
import workbench.container.l02.Timed
import workbench.container.l02.demo.app.BookingClient
import workbench.container.l02.demo.app.FlakyBooking
import workbench.container.l02.demo.app.BookingScript
import java.lang.reflect.InvocationHandler
import java.lang.reflect.Proxy

// The JDK proxy of the container next to one whose handler forwards every method, equals included.
interface KPrinter {
    fun print(seat: String)
}

class KTicketPrinter : KPrinter {
    @Timed                                                            // on the class: a JDK proxy does not see it
    override fun print(seat: String) {}
}

fun main() {
    val c = Container(listOf(BookingScript::class.java, FlakyBooking::class.java))
    val booking = c.get(BookingClient::class.java)
    println("bean class: ${booking.javaClass.name} implements ${booking.javaClass.interfaces.map { it.simpleName }}")
    report("container's handler", booking)

    val target = FlakyBooking(BookingScript())
    val forwardAll = InvocationHandler { _, method, a -> method.invoke(target, *(a ?: emptyArray())) }   // equals too
    report("forward everything", Proxy.newProxyInstance(
        BookingClient::class.java.classLoader, arrayOf(BookingClient::class.java), forwardAll) as BookingClient)

    try {
        c.get(FlakyBooking::class.java)
    } catch (e: ContainerException) {
        println("get(FlakyBooking::class.java): ${e.message}")
    }
    try {
        Interception().check(KTicketPrinter::class.java)              // the container does this at its start
    } catch (e: ContainerException) {
        println("KTicketPrinter: ${e.message}")
    }
}

private fun report(name: String, p: BookingClient) {
    val listeners = mutableListOf(p)
    println("%-20s p.equals(p)=%s  listeners.remove(p)=%s  hashCode is identity=%s".format(
        name, p.equals(p), listeners.remove(p), p.hashCode() == System.identityHashCode(p)))
}

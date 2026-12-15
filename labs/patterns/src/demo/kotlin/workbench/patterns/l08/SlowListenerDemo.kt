package workbench.patterns.l08

import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.Executors

// A listener runs on the thread that publishes, so a slow listener makes each order slow.

private class OrderBus {
    private val listeners = CopyOnWriteArrayList<(String) -> Unit>()
    fun subscribe(listener: (String) -> Unit) { listeners += listener }
    fun publish(event: String) {
        for (l in listeners) l(event)
    }
}

private fun mail(item: String) = Thread.sleep(300)                // the mail server needs 300 ms

private fun measure(name: String, bus: OrderBus) {
    bus.publish("warm-up")
    val start = System.nanoTime()
    bus.publish("rye bread")
    println("%-30s %6.2f ms for one order".format(name, (System.nanoTime() - start) / 1e6))
}

fun main() {
    val fast = OrderBus()
    fast.subscribe { }
    measure("a fast listener", fast)

    val slow = OrderBus()
    slow.subscribe(::mail)
    measure("the email as a listener", slow)

    Executors.newVirtualThreadPerTaskExecutor().use { mailer ->
        val handOff = OrderBus()
        handOff.subscribe { item -> mailer.submit { mail(item) } }
        measure("the email on its own thread", handOff)
    }                                                             // close() waits for the two emails
}

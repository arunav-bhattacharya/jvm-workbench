package workbench.events.l02.demo.lapsed

import workbench.events.l02.demo.ParcelCollected
import workbench.events.l02.demo.ParcelEvent
import java.util.concurrent.CopyOnWriteArrayList

// The event model (ParcelEvent and friends) is in DemoModel.kt, one package up.

class Bus {
    private val handlers = CopyOnWriteArrayList<(ParcelEvent) -> Unit>()

    /** The handle: close() removes this handler. */
    fun subscribe(handler: (ParcelEvent) -> Unit): AutoCloseable {
        handlers += handler
        return AutoCloseable { handlers -= handler }
    }

    fun publish(event: ParcelEvent): Int = handlers.onEach { it(event) }.size
}

/** The screen of one rider. It wants to hear each event while the rider is logged in. */
class RiderScreen(bus: Bus) : AutoCloseable {
    var lines = 0
    private val subscription = bus.subscribe { lines++ }
    override fun close() = subscription.close()
}

/** 1,000 riders log in and out. How many handlers does one event call after that? */
fun main() {
    for (close in listOf(false, true)) {
        val bus = Bus()
        repeat(1_000) {
            val screen = RiderScreen(bus)                 // log in
            if (close) screen.close()                     // log out
        }
        val now = RiderScreen(bus)                        // one rider is logged in now
        println("%-22s one event calls %,5d handlers".format(
            if (close) "each screen closed:" else "no screen closed:", bus.publish(ParcelCollected("PP-7781", 2_500))))
        now.close()
    }
}

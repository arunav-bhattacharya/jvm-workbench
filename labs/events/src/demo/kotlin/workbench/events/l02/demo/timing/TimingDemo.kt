package workbench.events.l02.demo.timing

import workbench.events.l02.demo.ParcelDelivered
import workbench.events.l02.demo.ParcelEvent

// The event model (ParcelEvent and friends) is in DemoModel.kt, one package up.

fun interface Handler<in E : ParcelEvent> { fun handle(event: E) }

var clock = 0L                                               // a test clock in ms: no real wait
fun work(ms: Long) { clock += ms }

/** Around one handler: the same interface, plus the time. */
fun <E : ParcelEvent> Handler<E>.timed(name: String): Handler<E> {
    val inner = this
    return Handler { event ->
        val start = clock
        try { inner.handle(event) } finally { println("  %-10s %3d ms".format(name, clock - start)) }
    }
}

/** Around the delivery: one time for all handlers of the event. */
fun timedDelivery(handlers: List<Handler<ParcelEvent>>, event: ParcelEvent) {
    val start = clock
    handlers.forEach { it.handle(event) }                    // one after another, on the thread of the publisher
    println("  %-10s %3d ms".format("publish", clock - start))
}

/** The load board needs 2 ms, and the text message needs 300 ms. Who is slow? */
fun main() {
    val load = Handler<ParcelEvent> { work(2) }
    val texts = Handler<ParcelEvent> { work(300) }
    val delivery = ParcelDelivered("PP-7781", 2_500)
    println("a link of the chain:")
    timedDelivery(listOf(load, texts), delivery)
    println("a wrapper around each handler:")
    timedDelivery(listOf(load.timed("load"), texts.timed("texts")), delivery)
}

package workbench.reactive.l07

import org.reactivestreams.Subscription
import reactor.core.Scannable
import reactor.core.publisher.BaseSubscriber
import reactor.core.publisher.Flux
import reactor.core.publisher.FluxSink
import reactor.core.scheduler.Schedulers
import java.time.Duration
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.AtomicReference

private fun sleep(ms: Long) {
    try {
        Thread.sleep(ms)
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()
    }
}

private fun push(name: String, strategy: FluxSink.OverflowStrategy?) {
    val website = { sink: FluxSink<Int> ->                              // a callback source: it does not look at requests
        for (order in 1..1_000_000) {
            sink.next(order)
        }
    }
    val orders: Flux<Int> = if (strategy == null) Flux.create(website) else Flux.create(website, strategy)

    val arrived = AtomicInteger()
    val error = AtomicReference("no error")
    val subscription = AtomicReference<Subscription>()
    orders.subscribe(object : BaseSubscriber<Int>() {
        override fun hookOnSubscribe(s: Subscription) {
            subscription.set(s)
            request(10)
        }

        override fun hookOnNext(order: Int) {
            arrived.incrementAndGet()
        }

        override fun hookOnError(e: Throwable) {
            error.set("error: " + e.message)
        }
    })
    val waiting = Scannable.from(subscription.get()).scan(Scannable.Attr.BUFFERED)
    println("  %-12s %2d orders arrived, %6d wait in memory, %s".format(name, arrived.get(), waiting, error.get()))
}

/** A buffer with no size does not slow the source. The items that the subscriber did not take wait in memory. */
fun main() {
    println("1. onBackpressureBuffer() between the thermometer and the screen")
    val sent = AtomicLong()
    val shown = AtomicLong()
    val screen = Flux.interval(Duration.ofMillis(1))                    // one reading each millisecond
        .doOnNext { sent.incrementAndGet() }
        .onBackpressureBuffer()                                         // no size: it keeps each reading
        .publishOn(Schedulers.single(), 1)                              // the screen asks for one reading at a time
        .subscribe {
            sleep(10)                                                   // and needs 10 ms to draw it
            shown.incrementAndGet()
        }
    for (i in 1..5) {
        Thread.sleep(100)
        val s = sent.get()
        val d = shown.get()
        println("  after %d ms: %3d readings sent, %2d shown, %3d wait in memory".format(i * 100, s, d, s - d))
    }
    screen.dispose()

    println("2. Flux.create: a callback pushes 1,000,000 orders, and the subscriber asked for 10")
    push("no strategy", null)
    push("LATEST", FluxSink.OverflowStrategy.LATEST)
    push("DROP", FluxSink.OverflowStrategy.DROP)
    push("ERROR", FluxSink.OverflowStrategy.ERROR)
}

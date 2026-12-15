package workbench.reactive.l07

import reactor.core.publisher.Flux
import reactor.core.scheduler.Schedulers
import java.time.Duration
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong

private fun run(title: String, strategy: (Flux<Long>) -> Flux<Long>) {
    val produced = AtomicLong()
    val seen = CopyOnWriteArrayList<Long>()
    var error: String? = null
    try {
        strategy(Flux.interval(Duration.ofMillis(1)).doOnNext(produced::set))
            .publishOn(Schedulers.single(), 1)          // the screen asks for one reading at a time
            .doOnNext { Thread.sleep(10) }              // and needs 10 ms to draw it
            .take(20)
            .doOnNext { seen += it }
            .blockLast()
    } catch (e: RuntimeException) {
        error = e.message
    }
    println("%-28s thermometer at reading %3d, screen got %s".format(title, produced.get(), seen))
    if (error != null) println("%30sthen the error: %s".format("", error))
}

/** A thermometer that cannot slow down (one reading each millisecond), and a screen that needs 10 ms for each reading. */
fun main() {
    run("1. no operator") { it }
    run("2. onBackpressureBuffer(10)") { it.onBackpressureBuffer(10) }
    val dropped = AtomicInteger()
    run("3. onBackpressureDrop") { it.onBackpressureDrop { dropped.incrementAndGet() } }
    println("%30s(%d readings dropped)".format("", dropped.get()))
    run("4. onBackpressureLatest") { it.onBackpressureLatest() }
    run("5. onBackpressureError") { it.onBackpressureError() }
}

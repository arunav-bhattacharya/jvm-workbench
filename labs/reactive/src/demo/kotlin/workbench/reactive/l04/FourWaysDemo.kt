package workbench.reactive.l04

import reactor.core.publisher.Flux
import java.time.Duration

// c0, c1, c2 after 30, 60 and 90 ms
private fun counter(): Flux<String> = Flux.interval(Duration.ofMillis(30)).map { i -> "c$i" }.take(3)

// w0, w1, w2 after 40, 80 and 120 ms
private fun web(): Flux<String> = Flux.interval(Duration.ofMillis(40)).map { i -> "w$i" }.take(3)

/** The same two order sources through four operators. Count the items that come out. */
fun main() {
    Flux.interval(Duration.ofMillis(1)).take(2).blockLast()        // warm up, so the times are fair
    show("merge        ", Flux.merge(counter(), web()))
    show("concat       ", Flux.concat(counter(), web()))
    show("zip          ", Flux.zip(counter(), web()) { c, w -> "$c+$w" })
    show("combineLatest", Flux.combineLatest(counter(), web()) { c, w -> "$c+$w" })
}

private fun show(name: String, joined: Flux<String>) {
    val t0 = System.nanoTime()
    val out = joined.collectList().block()!!
    println("%s %d items in %3d ms: %s".format(name, out.size, (System.nanoTime() - t0) / 1_000_000, out))
}

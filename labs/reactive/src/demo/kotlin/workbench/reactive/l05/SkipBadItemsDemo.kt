package workbench.reactive.l05

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono

private fun loavesInBox(line: Int): Int {
    val boxes = if (line == 4312) 0 else 2
    return 8 / boxes
}

/** To skip a bad item, handle the error in the Mono of that item, and not on the full stream. */
fun main() {
    val boxCounts: Flux<Int> = Flux.just(1, 2, 0, 4)

    val onStream = boxCounts.map { i -> 8 / i }.onErrorResume { Mono.empty() }.collectList().block()
    println("onErrorResume on the stream:   $onStream")

    val forEachItem = boxCounts
        .concatMap { i ->
            Mono.fromCallable { 8 / i }
                .doOnError { e -> println("  skipping $i: ${e.message}") }
                .onErrorResume { Mono.empty() }                            // only the Mono of this item ends
        }
        .collectList().block()
    println("onErrorResume for each item:   $forEachItem")

    val continued = boxCounts.map { i -> 8 / i }
        .onErrorContinue { _, item -> println("  onErrorContinue dropped $item") }
        .collectList().block()
    println("onErrorContinue:               $continued")

    // a night job: 10,000 order lines, and line 4312 asks for zero boxes
    val lines: Flux<Int> = Flux.range(1, 10_000)
    val jobOnStream = lines.map { line -> loavesInBox(line) }
        .onErrorResume { Mono.empty() }.count().block()
    val jobForEachLine = lines.concatMap { line ->
        Mono.fromCallable { loavesInBox(line) }.onErrorResume { Mono.empty() }
    }.count().block()
    println("10,000 lines, on the stream:   $jobOnStream results")
    println("10,000 lines, for each line:   $jobForEachLine results")
}

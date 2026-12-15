package workbench.reactive.l02

import reactor.core.publisher.Flux

/** One chain, three passes: subscribe goes up to the source, request goes up, and the items come down. */
fun main() {
    val pricesInCents: Flux<Int> = Flux.range(1, 2)
        .doFirst { println("subscribe reaches range") }
        .doOnRequest { println("request reaches range") }
        .doOnNext { euros -> println("item $euros leaves range") }
        .map { euros -> euros * 100 }
        .doFirst { println("subscribe reaches map") }
        .doOnRequest { println("request reaches map") }
        .doOnNext { cents -> println("item $cents leaves map") }
    println("assembly is done")

    pricesInCents.subscribe { cents -> println("subscriber got $cents") }
}

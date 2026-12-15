package workbench.reactive.l06

import reactor.core.publisher.Mono
import reactor.core.scheduler.Schedulers

private fun where(step: String) = println("  %-22s on %s".format(step, Thread.currentThread().name))

// a blocking call to the old stock database: it holds its thread for 100 ms
private fun loavesFor(shop: String): List<Int> {
    where("read the stock lines")
    Thread.sleep(100)
    return listOf(12, 30, 7)
}

// a calculation: it uses the processor and does not wait
private fun render(loaves: List<Int>): String {
    where("build the report")
    return "${loaves.size} lines, ${loaves.sum()} loaves"
}

private fun stockReport(shop: String): Mono<String> =
    Mono.fromCallable { loavesFor(shop) }               // lazy: the call runs at the subscription
        .subscribeOn(Schedulers.boundedElastic())       // the source runs on a thread that can wait
        .publishOn(Schedulers.parallel())               // the steps below run on a thread of parallel
        .map { loaves -> render(loaves) }

/** One chain with the two operators: a blocking read on boundedElastic, and then a calculation on parallel. */
fun main() {
    println("stockReport(\"shop-7\")")
    println("  -> " + stockReport("shop-7").block())
}

package workbench.reactive.l07

import reactor.core.publisher.Flux
import java.util.concurrent.CopyOnWriteArrayList

private fun show(title: String, operator: (Flux<Int>) -> Flux<Int>) {
    val requests = CopyOnWriteArrayList<Long>()
    val rows = Flux.range(1, 1_000).doOnRequest { requests += it }             // 1,000 order rows of a database
    val arrived = operator(rows).count().block()                               // count() asks for all rows
    val largest = requests.maxOrNull() ?: 0
    println("%-22s %4d rows arrived, %2d requests, the largest: %d".format(title, arrived, requests.size, largest))
    println("%-22s the first requests: %s".format("", requests.take(5)))
}

/** limitRate changes one request with no limit into small requests. Each row still arrives. */
fun main() {
    show("1. no limitRate") { it }
    show("2. limitRate(100)") { it.limitRate(100) }
    show("3. limitRate(100, 0)") { it.limitRate(100, 0) }
    show("4. take(100)") { it.take(100) }
}

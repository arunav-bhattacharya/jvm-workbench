package workbench.reactive.l08

import reactor.core.Disposable
import reactor.core.publisher.Sinks
import java.util.concurrent.CopyOnWriteArrayList

private fun listen(sink: Sinks.Many<Int>, got: MutableList<String>): Disposable =
    sink.asFlux().subscribe(
        { item -> got += "$item" },
        { error -> got += "error: ${error.message}" },
        { got += "completed" })

private fun script(kind: String, sink: Sinks.Many<Int>) {
    val a = CopyOnWriteArrayList<String>()
    val b = CopyOnWriteArrayList<String>()
    val c = CopyOnWriteArrayList<String>()
    val results = mutableListOf<Sinks.EmitResult>()

    results += sink.tryEmitNext(1)                            // no subscriber is there
    val first = listen(sink, a)
    results += sink.tryEmitNext(2)
    val second = listen(sink, b)
    results += sink.tryEmitNext(3)
    first.dispose()
    second.dispose()                                          // each subscriber left
    listen(sink, c)
    results += sink.tryEmitNext(4)

    println(kind)
    println("   A, there before item 2:   $a")
    println("   B, there before item 3:   $b")
    println("   C, after A and B left:    $c")
    println("   the four results:         $results")
}

/** One script on four kinds of sink. Which subscriber gets which item? */
fun main() {
    script("1. multicast().onBackpressureBuffer()", Sinks.many().multicast().onBackpressureBuffer())
    script("2. multicast().directBestEffort()", Sinks.many().multicast().directBestEffort())
    script("3. replay().limit(2)", Sinks.many().replay().limit(2))
    script("4. unicast().onBackpressureBuffer()", Sinks.many().unicast().onBackpressureBuffer())
}

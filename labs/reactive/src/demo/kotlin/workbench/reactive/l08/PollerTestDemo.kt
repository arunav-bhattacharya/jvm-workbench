package workbench.reactive.l08

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import reactor.test.StepVerifier
import java.time.Duration
import java.util.concurrent.TimeoutException
import java.util.concurrent.atomic.AtomicInteger

private enum class Status { BAKING, DONE }

/** A stand-in for the oven. It gives its answers in sequence, and then it repeats the last answer. */
private class FakeOven(private vararg val answers: Status) {
    val calls = AtomicInteger()

    fun status(cakeId: String): Mono<Status> =
        Mono.fromSupplier { answers[minOf(calls.getAndIncrement(), answers.size - 1)] }
}

// the code that the tests check
private fun awaitDone(oven: FakeOven, cakeId: String): Mono<Status> =
    Flux.interval(Duration.ofSeconds(30))                     // ask each 30 seconds
        .concatMap { oven.status(cakeId) }                    // one call at a time
        .filter { status -> status == Status.DONE }
        .next()                                               // the first DONE, and then no more calls
        .timeout(Duration.ofMinutes(5))

/** Two tests of a poller that asks each 30 seconds and stops after 5 minutes. How long do the tests take? */
fun main() {
    val oven = FakeOven(Status.BAKING, Status.BAKING, Status.DONE)
    val first = StepVerifier.withVirtualTime { awaitDone(oven, "cake-7") }   // make the chain in the supplier
        .expectSubscription()                                  // before each expectNoEvent
        .expectNoEvent(Duration.ofSeconds(89))                 // no signal before the third answer
        .thenAwait(Duration.ofSeconds(1))
        .expectNext(Status.DONE)
        .expectComplete()
        .verify(Duration.ofSeconds(1))                         // a limit on the real clock
    println("1. DONE at the third answer: passed in ${first.toMillis()} ms of real time, with ${oven.calls.get()} calls to the oven")

    val stuck = FakeOven(Status.BAKING)                        // this cake is never done
    val second = StepVerifier.withVirtualTime { awaitDone(stuck, "cake-8") }
        .expectSubscription()
        .thenAwait(Duration.ofMinutes(5))                      // move the clock to the time limit
        .expectError(TimeoutException::class.java)
        .verify(Duration.ofSeconds(1))
    println("2. an oven that is never done: TimeoutException, passed in ${second.toMillis()} ms of real time, with ${stuck.calls.get()} calls to the oven")
}

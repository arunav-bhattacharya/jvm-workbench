package workbench.reactive.l08;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;
import reactor.test.StepVerifier;

import java.time.Duration;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicInteger;

/** Two tests of a poller that asks each 30 seconds and stops after 5 minutes. How long do the tests take? */
public class PollerTestDemo {
    enum Status { BAKING, DONE }

    /** A stand-in for the oven. It gives its answers in sequence, and then it repeats the last answer. */
    static class FakeOven {
        final Status[] answers;
        final AtomicInteger calls = new AtomicInteger();

        FakeOven(Status... answers) {
            this.answers = answers;
        }

        Mono<Status> status(String cakeId) {
            return Mono.fromSupplier(() -> answers[Math.min(calls.getAndIncrement(), answers.length - 1)]);
        }
    }

    // the code that the tests check
    static Mono<Status> awaitDone(FakeOven oven, String cakeId) {
        return Flux.interval(Duration.ofSeconds(30))              // ask each 30 seconds
                .concatMap(tick -> oven.status(cakeId))           // one call at a time
                .filter(status -> status == Status.DONE)
                .next()                                           // the first DONE, and then no more calls
                .timeout(Duration.ofMinutes(5));
    }

    public static void main(String[] args) {
        FakeOven oven = new FakeOven(Status.BAKING, Status.BAKING, Status.DONE);
        Duration first = StepVerifier.withVirtualTime(() -> awaitDone(oven, "cake-7"))   // make the chain in the supplier
                .expectSubscription()                              // before each expectNoEvent
                .expectNoEvent(Duration.ofSeconds(89))             // no signal before the third answer
                .thenAwait(Duration.ofSeconds(1))
                .expectNext(Status.DONE)
                .expectComplete()
                .verify(Duration.ofSeconds(1));                    // a limit on the real clock
        System.out.println("1. DONE at the third answer: passed in " + first.toMillis()
                + " ms of real time, with " + oven.calls.get() + " calls to the oven");

        FakeOven stuck = new FakeOven(Status.BAKING);               // this cake is never done
        Duration second = StepVerifier.withVirtualTime(() -> awaitDone(stuck, "cake-8"))
                .expectSubscription()
                .thenAwait(Duration.ofMinutes(5))                  // move the clock to the time limit
                .expectError(TimeoutException.class)
                .verify(Duration.ofSeconds(1));
        System.out.println("2. an oven that is never done: TimeoutException, passed in " + second.toMillis()
                + " ms of real time, with " + stuck.calls.get() + " calls to the oven");
    }
}

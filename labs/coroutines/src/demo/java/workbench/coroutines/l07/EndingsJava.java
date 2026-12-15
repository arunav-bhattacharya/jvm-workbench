// Java equivalent of Endings.kt: doFinally gets a signal for each end of a Reactor Flux
// (onComplete, onError or cancel), and retry(1) subscribes again from the top.
package workbench.coroutines.l07;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.publisher.Flux;

public class EndingsJava {
    static Flux<String> note(boolean torn) {
        Flux<String> start = Flux.just("flour", "eggs");
        Flux<String> rest = torn ? Flux.error(new UncheckedIOException(new IOException("delivery note torn"))) : Flux.just("butter");
        return Flux.concat(start, rest);
    }

    static Flux<String> watched(Flux<String> flux) {
        return flux.doFinally(signal -> System.out.println("   doFinally: signal = " + signal));
    }

    static void run(Runnable collect) {
        try { collect.run(); } catch (RuntimeException e) { System.out.println("   the caller got: " + e); }
    }

    public static void main(String[] args) {
        System.out.println("1. a normal end");
        watched(note(false)).blockLast();

        System.out.println("2. the note is torn");
        run(() -> watched(note(true)).blockLast());

        System.out.println("3. the consumer fails");
        run(() -> watched(note(false)).doOnNext(item -> { throw new IllegalStateException("pantry shelf full"); }).blockLast());

        System.out.println("4. the consumer stops early, with take(1)");
        watched(note(false)).take(1).blockLast();

        System.out.println("5. the note is torn, and doFinally is below onErrorResume");
        watched(note(true).onErrorResume(e -> Flux.just("ABORTED"))).blockLast();

        System.out.println("6. retry(1): the first try fails after flour");
        AtomicInteger tries = new AtomicInteger();
        Flux<String> shaky = Flux.defer(() -> {
            int n = tries.incrementAndGet();
            System.out.println("   try " + n + " starts at the top");
            return n == 1
                ? Flux.concat(Flux.just("flour"), Flux.error(new UncheckedIOException(new IOException("delivery note torn"))))
                : Flux.just("flour", "eggs");
        });
        shaky.retry(1).doOnNext(item -> System.out.println("   consume " + item)).blockLast();
    }
}

package workbench.reactive.l03;

import reactor.core.publisher.Flux;

import java.time.Duration;

/** A search box on the bakery's website: each new prefix cancels the lookup for the previous one. */
public class SwitchMapDemo {
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    // a lookup that streams up to three suggestions, one every 60 ms
    static Flux<String> suggestions(String prefix) {
        return Flux.interval(Duration.ofMillis(60))
                .map(n -> prefix + "-match" + n)
                .take(3)
                .doOnCancel(() -> System.out.println("  cancelled lookup for " + prefix + " after " + ms() + " ms"));
    }

    public static void main(String[] args) {
        Flux.just(1).delayElements(Duration.ofMillis(1)).blockLast();   // warm up, so the times are fair
        t0 = System.nanoTime();
        Flux<String> typed = Flux.just("cr", "cro")
                .delayElements(Duration.ofMillis(100))                 // one prefix every 100 ms
                .doOnNext(p -> System.out.println("typed " + p + " after " + ms() + " ms"));

        var shown = typed
                .switchMap(SwitchMapDemo::suggestions)
                .doOnNext(s -> System.out.println("show " + s + " after " + ms() + " ms"))
                .collectList()
                .block();
        System.out.println("all shown: " + shown);
    }
}

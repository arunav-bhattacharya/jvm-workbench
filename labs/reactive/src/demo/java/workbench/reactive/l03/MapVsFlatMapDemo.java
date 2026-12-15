package workbench.reactive.l03;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

/** map with a function that returns a Mono ices no cake. flatMap subscribes to each Mono. */
public class MapVsFlatMapDemo {
    static final AtomicInteger started = new AtomicInteger();

    // the icing machine: cake i takes i x 100 ms, and the work starts on subscribe
    static Mono<String> ice(int cake) {
        return Mono.delay(Duration.ofMillis(cake * 100L))
                .map(tick -> "cake " + cake)
                .doOnSubscribe(s -> started.incrementAndGet());
    }

    public static void main(String[] args) {
        List<Mono<String>> forms = Flux.just(3, 1, 2)
                .map(MapVsFlatMapDemo::ice)                    // Flux<Mono<String>>: nothing subscribes to the Monos
                .collectList().block();
        System.out.println("map:     " + forms.size() + " items of type Mono, icing started for " + started.get() + " cakes");

        long t0 = System.nanoTime();
        List<String> iced = Flux.just(3, 1, 2)
                .flatMap(MapVsFlatMapDemo::ice)                // Flux<String>: flatMap subscribes to each Mono
                .doOnNext(c -> System.out.printf("  %s is iced after %d ms%n", c, (System.nanoTime() - t0) / 1_000_000))
                .collectList().block();
        System.out.println("flatMap: " + iced + ", icing started for " + started.get() + " cakes");
    }
}

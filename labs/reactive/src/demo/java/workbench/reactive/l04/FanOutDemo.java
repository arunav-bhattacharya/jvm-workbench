package workbench.reactive.l04;

import reactor.core.publisher.Mono;

import java.time.Duration;

/** Three lookups for one quote: one after the other, and then all at once with Mono.zip. */
public class FanOutDemo {
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    static Mono<String> lookup(String name, String value, long millis) {
        return Mono.delay(Duration.ofMillis(millis)).thenReturn(value)
                .doOnSubscribe(s -> System.out.printf("  [%3d ms] %s lookup starts%n", ms(), name));
    }

    public static void main(String[] args) {
        Mono.zip(Mono.delay(Duration.ofMillis(1)), Mono.just(1)).block();   // warm up, so the times are fair
        String.format("%3d", 0);

        System.out.println("one after the other:");
        t0 = System.nanoTime();
        String slow = lookup("price", "24.00", 100)
                .flatMap(price -> lookup("delivery fee", "3.50", 300)
                        .flatMap(fee -> lookup("tax rate", "0.08", 200)
                                .map(tax -> price + ", " + fee + ", " + tax)))
                .block();
        System.out.printf("  quote [%s] after %d ms%n", slow, ms());

        System.out.println("Mono.zip:");
        t0 = System.nanoTime();
        var t = Mono.zip(lookup("price", "24.00", 100), lookup("delivery fee", "3.50", 300), lookup("tax rate", "0.08", 200))
                .block();
        System.out.printf("  quote [%s, %s, %s] after %d ms%n", t.getT1(), t.getT2(), t.getT3(), ms());
    }
}

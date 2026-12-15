package workbench.reactive.l05;

import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.concurrent.TimeoutException;

/** timeout changes a wait with no answer into an error that the chain can handle. */
public class TimeoutDemo {
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    public static void main(String[] args) {
        // the price service answers after 300 ms
        Mono<String> slowPrice = Mono.delay(Duration.ofMillis(300)).thenReturn("price of flour: 0.92")
                .doOnCancel(() -> System.out.printf("  [%3d ms] slow call cancelled%n", ms()));

        Mono.delay(Duration.ofMillis(5)).timeout(Duration.ofMillis(1)).onErrorComplete().block();   // warm up
        String.format("%3d", 0);

        System.out.println("1. no timeout");
        t0 = System.nanoTime();
        String fresh = slowPrice.block();
        System.out.printf("  [%3d ms] %s%n", ms(), fresh);

        System.out.println("2. timeout(100 ms)");
        t0 = System.nanoTime();
        try {
            slowPrice.timeout(Duration.ofMillis(100)).block();
        } catch (RuntimeException e) {
            System.out.printf("  [%3d ms] %s%n", ms(), e.getCause());
        }

        System.out.println("3. timeout(100 ms) with a fallback");
        t0 = System.nanoTime();
        String price = slowPrice.timeout(Duration.ofMillis(100))
                .onErrorResume(TimeoutException.class, e -> Mono.just("price of the day before: 0.90"))
                .block();
        System.out.printf("  [%3d ms] %s%n", ms(), price);
    }
}

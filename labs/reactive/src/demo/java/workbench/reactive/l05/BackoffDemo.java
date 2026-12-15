package workbench.reactive.l05;

import reactor.core.publisher.Mono;
import reactor.util.retry.Retry;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;

/** Retry.backoff waits before each retry, and each wait is two times as long as the wait before it. */
public class BackoffDemo {
    static class MillBusy extends RuntimeException {
        MillBusy() { super("mill busy"); }
    }

    static class OrderRefused extends RuntimeException {
        OrderRefused() { super("no rye flour"); }
    }

    static final AtomicInteger calls = new AtomicInteger();
    static long t0;

    /** One call to the mill. The mill is busy for the first {@code busyCalls} calls. */
    static Mono<String> order(int busyCalls) {
        return Mono.fromCallable(() -> {
            int n = calls.incrementAndGet();
            System.out.printf("  [%3d ms] call %d to the mill%n", (System.nanoTime() - t0) / 1_000_000, n);
            if (n <= busyCalls) throw new MillBusy();
            return "CONFIRMED";
        });
    }

    static Mono<String> refusedOrder() {
        return Mono.fromCallable(() -> {
            System.out.printf("  [%3d ms] call %d to the mill%n", (System.nanoTime() - t0) / 1_000_000, calls.incrementAndGet());
            throw new OrderRefused();
        });
    }

    public static void main(String[] args) {
        Mono.fromCallable(() -> 1).retryWhen(Retry.backoff(1, Duration.ofMillis(1))).block();   // warm up
        Mono.error(new MillBusy()).retryWhen(Retry.backoff(1, Duration.ofMillis(1))).onErrorComplete().block();
        String.format("%3d", 0);

        start("1. the mill is busy two times");
        System.out.println("  -> " + order(2)
                .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0))
                .block());

        start("2. the mill is busy each time");
        try {
            order(Integer.MAX_VALUE)
                    .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0))
                    .block();
        } catch (RuntimeException e) {
            System.out.println("  -> " + e + "\n     cause: " + e.getCause());
        }

        start("3. the mill refuses the order, and the filter passes only MillBusy");
        try {
            refusedOrder()
                    .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0)
                            .filter(e -> e instanceof MillBusy))
                    .block();
        } catch (RuntimeException e) {
            System.out.println("  -> " + e);
        }
    }

    static void start(String title) {
        System.out.println(title);
        calls.set(0);
        t0 = System.nanoTime();
    }
}

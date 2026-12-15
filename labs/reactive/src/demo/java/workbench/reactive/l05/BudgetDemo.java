package workbench.reactive.l05;

import reactor.core.publisher.Mono;
import reactor.util.retry.Retry;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;

/** The place of timeout in the chain decides what it limits: one attempt, or the full call. */
public class BudgetDemo {
    static final AtomicInteger calls = new AtomicInteger();
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    /** One call to the mill. The mill gives no answer to the first {@code silentCalls} calls. */
    static Mono<String> order(int silentCalls) {
        return Mono.defer(() -> {
            int n = calls.incrementAndGet();
            System.out.printf("  [%3d ms] call %d to the mill%n", ms(), n);
            return n <= silentCalls ? Mono.<String>never() : Mono.just("CONFIRMED");
        });
    }

    public static void main(String[] args) {
        Mono.never().timeout(Duration.ofMillis(1))                                   // warm up
                .retryWhen(Retry.backoff(1, Duration.ofMillis(1))).onErrorComplete().block();
        String.format("%3d", 0);

        start("1. one timeout below retryWhen: 500 ms for the full call");
        run(order(1)
                .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0))
                .timeout(Duration.ofMillis(500)));

        start("2. one timeout above retryWhen: 100 ms for each attempt");
        run(order(1)
                .timeout(Duration.ofMillis(100))
                .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0)));

        start("3. the two timeouts, and a mill that never answers");
        run(order(Integer.MAX_VALUE)
                .timeout(Duration.ofMillis(100))                                     // each attempt
                .retryWhen(Retry.backoff(5, Duration.ofMillis(50)).jitter(0))
                .timeout(Duration.ofMillis(500)));                                   // the full call
    }

    static void run(Mono<String> chain) {
        try {
            String answer = chain.block();
            System.out.printf("  [%3d ms] -> %s (calls to the mill: %d)%n", ms(), answer, calls.get());
        } catch (RuntimeException e) {
            System.out.printf("  [%3d ms] -> %s (calls to the mill: %d)%n", ms(), e.getCause().getClass().getSimpleName(), calls.get());
        }
    }

    static void start(String title) {
        System.out.println(title);
        calls.set(0);
        t0 = System.nanoTime();
    }
}

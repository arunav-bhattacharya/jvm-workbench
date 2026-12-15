package workbench.reactive.l05;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.util.concurrent.atomic.AtomicInteger;

/** A retry subscribes again. What runs again depends on how the source was built. */
public class RetryDemo {
    static final AtomicInteger calls = new AtomicInteger();
    static long t0;

    // the mill is busy on the first two calls, and it confirms the third call
    static String callMill() {
        int n = calls.incrementAndGet();
        System.out.printf("  [%3d ms] call %d to the mill%n", (System.nanoTime() - t0) / 1_000_000, n);
        if (n < 3) throw new IllegalStateException("mill busy");
        return "CONFIRMED";
    }

    static String millIsDown() {
        callMill();
        throw new IllegalStateException("mill down");
    }

    // a client that calls the mill when the method is called, and wraps the answer in a Mono
    static Mono<String> eagerClient() {
        try {
            return Mono.just(callMill());
        } catch (RuntimeException e) {
            return Mono.error(e);
        }
    }

    public static void main(String[] args) {
        Mono.fromCallable(() -> 1).retry(1).block();        // warm up, so the times are fair
        String.format("%3d", 0);

        start("1. retry(2) on a mill that is down");
        try {
            Mono.fromCallable(RetryDemo::millIsDown).retry(2).block();
        } catch (RuntimeException e) {
            System.out.println("  -> " + e);
        }

        start("2. retry(3) on an eager client");
        AtomicInteger eager = new AtomicInteger();
        try {
            eagerClient().doOnSubscribe(s -> eager.incrementAndGet()).retry(3).block();
        } catch (RuntimeException e) {
            System.out.println("  -> " + e + ", after " + eager.get() + " subscriptions");
        }

        start("3. retry(3) on the same client in Mono.defer");
        AtomicInteger lazy = new AtomicInteger();
        String answer = Mono.defer(RetryDemo::eagerClient).doOnSubscribe(s -> lazy.incrementAndGet()).retry(3).block();
        System.out.println("  -> " + answer + ", after " + lazy.get() + " subscriptions");

        start("4. retry(1) on a Flux that fails after two loaves, one time");
        AtomicInteger trays = new AtomicInteger();
        Flux<String> oven = Flux.defer(() -> trays.incrementAndGet() == 1
                ? Flux.just("rye-1", "rye-2").concatWith(Flux.error(new IllegalStateException("oven stopped")))
                : Flux.just("rye-1", "rye-2", "rye-3"));
        System.out.println("  -> " + oven.retry(1).collectList().block());
    }

    static void start(String title) {
        System.out.println(title);
        calls.set(0);
        t0 = System.nanoTime();
    }
}

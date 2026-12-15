package workbench.reactive.l05;

import reactor.core.Exceptions;
import reactor.core.publisher.Mono;
import reactor.util.retry.Retry;

import java.time.Duration;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicInteger;

/** The full policy for one flour order: a lazy call, a timeout for each attempt, a backoff with a filter, and a fallback. */
public class PolicyDemo {
    static class MillBusyException extends RuntimeException {
        MillBusyException() { super("mill busy"); }
    }

    static class OrderRefusedException extends RuntimeException {
        OrderRefusedException() { super("no rye flour"); }
    }

    interface Mill {
        Mono<String> order(String orderId);
    }

    static Mono<String> place(Mill mill, String orderId) {
        return Mono.defer(() -> mill.order(orderId))                   // a new call for each attempt
                .timeout(Duration.ofMillis(500))                        // 500 ms for each attempt
                .retryWhen(Retry.backoff(3, Duration.ofMillis(100))     // 3 retries, so 4 attempts
                        .filter(e -> e instanceof MillBusyException || e instanceof TimeoutException))
                .onErrorResume(Exceptions::isRetryExhausted,            // no retry is left: the result is not known
                        e -> Mono.just("PENDING:" + orderId));
    }

    static final AtomicInteger calls = new AtomicInteger();

    /** A mill that gives one answer for each call: b = busy, s = silent, r = refused, c = confirmed. The last answer repeats. */
    static Mill mill(String script) {
        return orderId -> switch (script.charAt(Math.min(calls.getAndIncrement(), script.length() - 1))) {
            case 'b' -> Mono.error(new MillBusyException());
            case 's' -> Mono.never();
            case 'r' -> Mono.error(new OrderRefusedException());
            default -> Mono.just("CONFIRMED");
        };
    }

    public static void main(String[] args) {
        place(mill("bc"), "warm-up").block();                           // warm up, so the times are fair
        run("busy two times:      ", "bbc", "flour-1");
        run("busy each time:      ", "b", "flour-2");
        run("refused:             ", "r", "flour-3");
        run("silent, then an answer:", "sc", "flour-4");
    }

    static void run(String title, String script, String orderId) {
        calls.set(0);
        long t0 = System.nanoTime();
        String result;
        try {
            result = place(mill(script), orderId).block();
        } catch (RuntimeException e) {
            result = "error: " + e.getMessage();
        }
        System.out.printf("%-23s %-20s %d calls, %4d ms%n", title, result, calls.get(), (System.nanoTime() - t0) / 1_000_000);
    }
}

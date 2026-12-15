package workbench.executors.l07;

import java.math.BigDecimal;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * Three suppliers give a price for a sack of flour: corner fails after 50 ms, market answers after 100 ms,
 * mill answers after 300 ms. Pass any, all, safe, limit or onelimit.
 */
public class FanOutDemo {
    static long t0;

    static void log(String msg) {
        System.out.printf("%4d ms  %s%n", (System.nanoTime() - t0) / 1_000_000, msg);
    }

    static CompletableFuture<BigDecimal> ask(String name, long ms, String price, ExecutorService io) {
        return CompletableFuture.supplyAsync(() -> {
            sleep(ms);
            if (price == null) {
                log(name + " fails");
                throw new IllegalStateException(name + " is closed today");
            }
            log(name + " answers " + price);
            return new BigDecimal(price);
        }, io);
    }

    /** One call that cannot fail: a failure becomes an empty Optional. */
    static CompletableFuture<Optional<BigDecimal>> safe(CompletableFuture<BigDecimal> call) {
        return call.handle((price, ex) -> ex == null ? Optional.of(price) : Optional.<BigDecimal>empty());
    }

    /** Waits for all calls, then takes the lowest price of the calls that answered. */
    static CompletableFuture<BigDecimal> lowest(List<CompletableFuture<Optional<BigDecimal>>> calls) {
        return CompletableFuture.allOf(calls.toArray(CompletableFuture[]::new))
                .thenApply(done -> calls.stream().map(CompletableFuture::join).flatMap(Optional::stream)
                        .min(Comparator.naturalOrder()).orElseThrow());
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length > 0 ? args[0] : "all";
        try (ExecutorService io = Executors.newFixedThreadPool(3, Thread.ofPlatform().name("io-", 1).factory())) {
            for (int i = 0; i < 3; i++) {                                   // start the threads and load the classes
                CompletableFuture.supplyAsync(() -> String.format("%4d", 0), io).join();
            }
            t0 = System.nanoTime();                                         // the clock starts here
            log("main asks three suppliers");
            List<CompletableFuture<BigDecimal>> asks = List.of(
                    ask("corner", 50, null, io), ask("market", 100, "21.50", io), ask("mill", 300, "19.80", io));
            CompletableFuture<?> result = switch (mode) {
                // the first future that completes decides, also when it completes with a failure
                case "any" -> CompletableFuture.anyOf(asks.toArray(CompletableFuture[]::new));
                // waits for all three, then fails because one of them failed
                case "all" -> CompletableFuture.allOf(asks.toArray(CompletableFuture[]::new))
                        .thenApply(done -> asks.stream().map(CompletableFuture::join).min(Comparator.naturalOrder()).orElseThrow());
                // each call has its own time limit of 200 ms, and cannot fail
                case "limit" -> lowest(asks.stream().map(f -> safe(f.orTimeout(200, TimeUnit.MILLISECONDS))).toList());
                // one time limit of 200 ms for all calls together
                case "onelimit" -> lowest(asks.stream().map(FanOutDemo::safe).toList()).orTimeout(200, TimeUnit.MILLISECONDS);
                // "safe": each call cannot fail, so allOf cannot fail
                default -> lowest(asks.stream().map(FanOutDemo::safe).toList());
            };
            result.handle((v, ex) -> {
                log(mode + ": " + (ex == null ? "result " + v : "failed with " + (ex.getCause() != null ? ex.getCause() : ex)));
                return null;
            }).join();
        }
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

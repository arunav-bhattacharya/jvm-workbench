package workbench.executors.l06;

import java.math.BigDecimal;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** A Future makes the caller wait for the price. A CompletableFuture takes a next step, and the caller goes on. */
public class NextStepDemo {
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    static BigDecimal priceEur() {
        sleep(300);                                        // the cart service
        return new BigDecimal("100.00");
    }

    public static void main(String[] args) throws Exception {
        try (ExecutorService io = Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory())) {
            io.submit(() -> "warm").get();                 // start a thread and load the classes before the two measures
            t0 = System.nanoTime();
            Future<BigDecimal> future = io.submit(NextStepDemo::priceEur);
            BigDecimal p = future.get();                   // main waits here
            System.out.printf("Future:            main waited %d ms in get() for %s%n", ms(), p);

            t0 = System.nanoTime();
            CompletableFuture<BigDecimal> price = CompletableFuture.supplyAsync(NextStepDemo::priceEur, io);
            price.thenAccept(v -> System.out.printf("CompletableFuture: the next step got %s after %d ms, on %s%n",
                    v, ms(), Thread.currentThread().getName()));
            System.out.printf("CompletableFuture: main was free after %d ms%n", ms());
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

package workbench.executors.l07;

import java.math.BigDecimal;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/** A call of 600 ms to a slow supplier, with orTimeout(200 ms). Pass "cancel" to call cancel(true) after 200 ms. */
public class KeepsRunningDemo {
    static long t0;

    static void log(String msg) {
        System.out.printf("%4d ms  %-38s %s%n", (System.nanoTime() - t0) / 1_000_000, Thread.currentThread().getName(), msg);
    }

    public static void main(String[] args) throws Exception {
        boolean cancel = args.length > 0 && args[0].equals("cancel");
        try (ExecutorService io = Executors.newFixedThreadPool(1, Thread.ofPlatform().name("io-", 1).factory())) {
            CompletableFuture.supplyAsync(() -> String.format("%4d", 0), io).join();   // start the thread, load the classes
            t0 = System.nanoTime();                                                    // the clock starts here
            log("starts the call");
            CompletableFuture<BigDecimal> price = CompletableFuture.supplyAsync(() -> {
                try {
                    Thread.sleep(600);                     // the slow supplier
                } catch (InterruptedException e) {
                    log("interrupted: the call stops here");
                    throw new IllegalStateException(e);
                }
                log("the supplier answered, and nobody waits for the answer");
                return new BigDecimal("19.80");
            }, io);

            if (cancel) {
                Thread.sleep(200);
                log("cancel(true) returned " + price.cancel(true));
            } else {
                price.orTimeout(200, TimeUnit.MILLISECONDS);
            }
            price.handle((v, ex) -> {
                log("the future completed with " + (ex == null ? v : ex.getClass().getSimpleName()));
                return null;
            }).join();
        }   // close() waits for the call, which still runs
        log("the pool closed");
    }
}

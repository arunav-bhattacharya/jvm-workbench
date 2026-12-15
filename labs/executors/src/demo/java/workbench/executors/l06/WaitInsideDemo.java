package workbench.executors.l06;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * A step that calls join() holds its pool thread. The pool has one thread, so the problem shows in the first run.
 * Pass "compose" for the version with thenCompose.
 */
public class WaitInsideDemo {
    static volatile Thread ioThread;

    static BigDecimal priceEur() {
        ioThread = Thread.currentThread();
        sleep(100);                                        // the cart service
        return new BigDecimal("100.00");
    }

    static BigDecimal eurToUsd() {
        sleep(100);                                        // the exchange-rate service
        return new BigDecimal("1.0842");
    }

    public static void main(String[] args) throws Exception {
        boolean compose = args.length > 0 && args[0].equals("compose");
        // daemon threads: the JVM can end while a thread still waits
        ExecutorService io = Executors.newFixedThreadPool(1, Thread.ofPlatform().name("io-", 1).daemon(true).factory());
        long t0 = System.nanoTime();
        CompletableFuture<BigDecimal> price = CompletableFuture.supplyAsync(WaitInsideDemo::priceEur, io);
        CompletableFuture<BigDecimal> usd = compose
                // the step returns the future of the rate call, and the io thread is free at once
                ? price.thenCompose(p -> CompletableFuture.supplyAsync(WaitInsideDemo::eurToUsd, io).thenApply(p::multiply))
                // the step waits on the io thread for a rate call that needs the io thread
                : price.thenApply(p -> p.multiply(CompletableFuture.supplyAsync(WaitInsideDemo::eurToUsd, io).join()));
        try {
            BigDecimal result = usd.get(1, TimeUnit.SECONDS);           // the one wait, at the edge, with a time limit
            System.out.printf("result %s USD after %d ms%n", result.setScale(2, RoundingMode.HALF_EVEN), (System.nanoTime() - t0) / 1_000_000);
        } catch (TimeoutException e) {
            System.out.printf("no result after %d ms: get(1, SECONDS) threw TimeoutException%n", (System.nanoTime() - t0) / 1_000_000);
            System.out.println("thread " + ioThread.getName() + " is " + ioThread.getState());
            io.shutdownNow();                                           // sends an interrupt to io-1
            Thread.sleep(100);
            System.out.println("after shutdownNow(): " + ioThread.getName() + " is " + ioThread.getState());
        }
        io.shutdownNow();
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

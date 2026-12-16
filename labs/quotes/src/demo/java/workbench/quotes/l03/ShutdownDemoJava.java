// Java equivalent with an ExecutorService: shutdownNow, awaitTermination, and a grace period before them
package workbench.quotes.l03;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** Three requests of 100, 300 and 2,000 ms are in flight. Stop the service in three ways. Real time. */
public class ShutdownDemoJava {
    interface How { void stop(ExecutorService pool) throws InterruptedException; }

    static void stop(String name, How how) throws InterruptedException {
        ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();
        AtomicInteger answered = new AtomicInteger(), running = new AtomicInteger(3);
        for (long ms : new long[] {100, 300, 2_000}) {                       // three requests in flight
            pool.submit(() -> {
                try {
                    Thread.sleep(ms);
                    answered.incrementAndGet();
                } catch (InterruptedException e) {
                    // no answer
                } finally {
                    sleep(20);                                               // give the connection of the courier back
                    running.decrementAndGet();
                }
            });
        }
        sleep(10);
        long t0 = System.nanoTime();
        how.stop(pool);
        System.out.printf("%-21s returns after %3d ms   answered: %d of 3   tasks that still run: %d%n",
                name, (System.nanoTime() - t0) / 1_000_000, answered.get(), running.get());
        pool.awaitTermination(5, TimeUnit.SECONDS);
    }

    static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    public static void main(String[] args) throws InterruptedException {
        stop("shutdownNow()", ExecutorService::shutdownNow);
        stop("and awaitTermination", pool -> { pool.shutdownNow(); pool.awaitTermination(5, TimeUnit.SECONDS); });
        stop("500 ms, then the same", pool -> {
            pool.shutdown();
            if (!pool.awaitTermination(500, TimeUnit.MILLISECONDS)) {        // the grace period
                pool.shutdownNow();
                pool.awaitTermination(5, TimeUnit.SECONDS);
            }
        });
    }
}

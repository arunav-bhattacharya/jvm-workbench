package workbench.vthreads.l03;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;

/**
 * Each checkout calls the stock service (60 ms, no limit) and then saves the order in the
 * shop's database (10 ms, at most 20 at once). Two ways to respect the database limit:
 * a pool of 20 virtual threads, or one virtual thread per request plus a Semaphore(20).
 *
 * <p>Arg: the limit of the database. Default: 20.
 */
public class PoolVsSemaphoreDemo {
    static final int REQUESTS = 1_000;

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public static void main(String[] args) {
        final int DB_LIMIT = args.length > 0 ? Integer.parseInt(args[0]) : 20;

        // A: the anti-pattern. The pool size limits the database, and also everything else.
        long t0 = System.nanoTime();
        try (ExecutorService pool = Executors.newFixedThreadPool(DB_LIMIT, Thread.ofVirtual().factory())) {
            for (int i = 0; i < REQUESTS; i++) {
                pool.execute(() -> {
                    sleep(60);                      // stock check: needs no limit
                    sleep(10);                      // save the order: needs the limit
                });
            }
        }
        System.out.printf("pool of %d virtual threads:        %,5d ms%n", DB_LIMIT, (System.nanoTime() - t0) / 1_000_000);

        // B: one virtual thread per request; the semaphore guards only the database call
        Semaphore db = new Semaphore(DB_LIMIT);
        long t1 = System.nanoTime();
        try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < REQUESTS; i++) {
                perTask.execute(() -> {
                    sleep(60);                      // all 1,000 stock checks overlap
                    try {
                        db.acquire();               // at most 20 inside the database
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                    try {
                        sleep(10);
                    } finally {
                        db.release();
                    }
                });
            }
        }
        System.out.printf("virtual thread per task + Semaphore(%d): %,5d ms%n", DB_LIMIT, (System.nanoTime() - t1) / 1_000_000);
    }
}

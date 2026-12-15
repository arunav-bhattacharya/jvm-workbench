package workbench.nio.l08;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 20 exports on virtual threads. Each export makes a query of 100 ms to a database that permits 4 queries at the same moment.
 * 1. No limit.   2. A Semaphore with as many permits as the database has.   Arg: the number of permits (default 4).
 */
public class ExportLimitDemo {
    public static void main(String[] args) throws Exception {
        int permits = args.length > 0 ? Integer.parseInt(args[0]) : 4;
        run("no limit", null);
        run("Semaphore(" + permits + ")", new Semaphore(permits));
    }

    static void run(String label, Semaphore slots) throws Exception {
        AtomicInteger inQuery = new AtomicInteger(), most = new AtomicInteger();
        long t0 = System.nanoTime();
        try (ExecutorService exports = Executors.newVirtualThreadPerTaskExecutor()) {   // close() waits for each task
            for (int i = 0; i < 20; i++) {
                exports.submit(() -> {
                    if (slots != null) slots.acquire();              // a wait here parks the virtual thread
                    try {
                        most.accumulateAndGet(inQuery.incrementAndGet(), Math::max);
                        Thread.sleep(100);                           // the query
                        inQuery.decrementAndGet();
                    } finally {
                        if (slots != null) slots.release();
                    }
                    return null;
                });
            }
        }
        System.out.printf("%-13s 20 exports of 100 ms on virtual threads -> %3d ms, at most %2d queries at the same moment%n",
                label, (System.nanoTime() - t0) / 1_000_000, most.get());
    }
}

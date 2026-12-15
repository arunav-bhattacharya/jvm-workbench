package workbench.vthreads.l03;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 5,000 orders, one virtual thread for each, and nothing limits the saves. The fake database
 * counts how many saves are inside it at one time. The real database accepts 20.
 *
 * <p>Args: orders, save ms. Default: 5000 10.
 */
public class NoLimitDemo {
    static final AtomicInteger inside = new AtomicInteger();
    static final AtomicInteger peak = new AtomicInteger();

    /** The fake database: a save sleeps, and the counters record the most saves at one time. */
    static String save(String orderId, long ms) throws InterruptedException {
        peak.accumulateAndGet(inside.incrementAndGet(), Math::max);
        try {
            Thread.sleep(ms);
            return "saved:" + orderId;
        } finally {
            inside.decrementAndGet();
        }
    }

    public static void main(String[] args) throws Exception {
        int orders = args.length > 0 ? Integer.parseInt(args[0]) : 5_000;
        long saveMs = args.length > 1 ? Long.parseLong(args[1]) : 10;

        long t0 = System.nanoTime();
        List<String> receipts = new ArrayList<>();
        try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
            // 1. fork: start every save before waiting for any
            List<Future<String>> futures = new ArrayList<>();
            for (int i = 0; i < orders; i++) {
                String id = "order-" + i;
                futures.add(perTask.submit(() -> save(id, saveMs)));
            }
            // 2. join: collect the answers in input order
            for (Future<String> f : futures) receipts.add(f.get());
        }   // 3. close() waits for any task that still runs
        long ms = (System.nanoTime() - t0) / 1_000_000;

        System.out.printf("%,d orders saved in %,d ms, first %s, last %s%n",
                receipts.size(), ms, receipts.getFirst(), receipts.getLast());
        System.out.printf("most saves inside the database at one time: %,d (the database accepts 20)%n", peak.get());
    }
}

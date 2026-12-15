package workbench.concurrency.l13;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicLong;

/**
 * The refund desk: the refunds for one sale of 10,000 cents must not add up to more than 10,000 cents.
 * A ledger that checks and then writes in two steps is tested in the usual way and with a stress test.
 * Then the stress test runs on a ledger that checks and writes in one compute() call.
 */
public class RefundRace {
    interface Ledger { boolean refund(long cents); }

    /** Check, then act: two threads can read the same total, and the two refunds are approved. */
    static final class CheckThenAct implements Ledger {
        final Map<String, Long> refunded = new ConcurrentHashMap<>();
        public boolean refund(long cents) {
            long already = refunded.getOrDefault("sale-1", 0L);     // read
            if (already + cents > 10_000) return false;             // check
            for (int i = 0; i < 200; i++) Thread.onSpinWait();      // write the audit line
            refunded.put("sale-1", already + cents);                // act
            return true;
        }
    }

    /** The check and the write in one compute() call: atomic for this sale. */
    static final class OneStep implements Ledger {
        final Map<String, Long> refunded = new ConcurrentHashMap<>();
        public boolean refund(long cents) {
            boolean[] approved = {false};
            refunded.compute("sale-1", (id, already) -> {
                long done = already == null ? 0 : already;
                if (done + cents > 10_000) return already;
                approved[0] = true;
                return done + cents;
            });
            return approved[0];
        }
    }

    /** One round: the threads start together if latch is true. Returns the cents that were approved. */
    static long round(Ledger ledger, int threads, int perThread, long cents, boolean latch) throws InterruptedException {
        AtomicLong approved = new AtomicLong();
        CountDownLatch go = new CountDownLatch(latch ? 1 : 0);
        Thread[] ts = new Thread[threads];
        for (int t = 0; t < threads; t++) {
            ts[t] = new Thread(() -> {
                try { go.await(); } catch (InterruptedException e) { return; }
                for (int i = 0; i < perThread; i++) if (ledger.refund(cents)) approved.addAndGet(cents);
            });
            ts[t].start();
        }
        go.countDown();
        for (Thread t : ts) t.join();
        return approved.get();
    }

    static void test(String name, java.util.function.Supplier<Ledger> fresh, int threads, int perThread, long cents, boolean latch)
            throws InterruptedException {
        int failed = 0;
        long most = 0;
        for (int r = 0; r < 20; r++) {
            long approved = round(fresh.get(), threads, perThread, cents, latch);
            if (approved > 10_000) failed++;                        // the invariant
            most = Math.max(most, approved);
        }
        System.out.printf("%s: failed %d of 20 rounds, most refunded: %,d of 10,000 cents%n", name, failed, most);
    }

    public static void main(String[] args) throws InterruptedException {
        test("check-then-act, usual test  (2 threads x 1 refund of 6,000 cents)", CheckThenAct::new, 2, 1, 6_000, false);
        test("check-then-act, stress test (8 threads x 2,000 refunds of 1 cent)", CheckThenAct::new, 8, 2_000, 1, true);
        test("one compute(),  stress test (8 threads x 2,000 refunds of 1 cent)", OneStep::new, 8, 2_000, 1, true);
    }
}

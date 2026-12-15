package workbench.jmm.l05;

import java.util.concurrent.CountDownLatch;
import java.util.function.Supplier;

/**
 * Eight threads call a lazy getter 10,000,000 times each, after the first call built the table.
 * Times three getters: a synchronized method, a double check on a volatile field, and a holder class.
 * An argument sets the number of threads: -Pargs=1 gives one thread.
 */
public class LockCostDemo {
    static final class SyncLazy {
        private Object table;

        synchronized Object get() {                   // each call takes the lock
            if (table == null) table = new Object();
            return table;
        }
    }

    static final class DoubleCheckLazy {
        private volatile Object table;

        Object get() {
            Object t = table;                         // each call after the first: one volatile read
            if (t != null) return t;
            synchronized (this) {
                t = table;
                if (t == null) {
                    t = new Object();
                    table = t;
                }
                return t;
            }
        }
    }

    static final class Holder {
        static final Object TABLE = new Object();     // each call after the first: one read of a static final field
    }

    static final int CALLS = 10_000_000;
    static int threads = 8;

    public static void main(String[] args) throws InterruptedException {
        if (args.length > 0) threads = Integer.parseInt(args[0]);
        SyncLazy sync = new SyncLazy();
        DoubleCheckLazy doubleCheck = new DoubleCheckLazy();
        for (int run = 1; run <= 3; run++) {
            System.out.printf("run %d: synchronized method %,6d ms   volatile double check %,4d ms   holder class %,4d ms%n",
                run, time(sync::get), time(doubleCheck::get), time(() -> Holder.TABLE));
        }
        System.out.printf("each time: %d thread(s), %,d calls for each thread%n", threads, CALLS);
    }

    static long time(Supplier<Object> getter) throws InterruptedException {
        CountDownLatch ready = new CountDownLatch(threads), go = new CountDownLatch(1);
        Thread[] callers = new Thread[threads];
        long[] sums = new long[threads];
        for (int i = 0; i < threads; i++) {
            int id = i;
            callers[i] = new Thread(() -> {
                ready.countDown();
                try { go.await(); } catch (InterruptedException e) { return; }
                long sum = 0;
                for (int k = 0; k < CALLS; k++) sum += getter.get().hashCode() & 1;   // use each result
                sums[id] = sum;
            }, "caller-" + i);
            callers[i].start();
        }
        ready.await();
        long start = System.nanoTime();
        go.countDown();
        for (Thread t : callers) t.join();
        return (System.nanoTime() - start) / 1_000_000;
    }
}

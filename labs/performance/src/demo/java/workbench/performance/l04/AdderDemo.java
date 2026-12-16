package workbench.performance.l04;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/** Four threads (or -Pargs=1, =8) count 10 million report requests each, into one AtomicLong and then into one LongAdder. */
public class AdderDemo {
    static final int PER_THREAD = 10_000_000;

    static long time(int threads, Runnable perThread) throws InterruptedException {
        CountDownLatch go = new CountDownLatch(1);
        Thread[] ts = new Thread[threads];
        for (int i = 0; i < threads; i++) {
            ts[i] = new Thread(() -> {
                try { go.await(); } catch (InterruptedException e) { return; }
                perThread.run();
            });
            ts[i].start();
        }
        long t0 = System.nanoTime();
        go.countDown();
        for (Thread t : ts) t.join();
        return (System.nanoTime() - t0) / 1_000_000;
    }

    public static void main(String[] args) throws InterruptedException {
        int threads = args.length > 0 ? Integer.parseInt(args[0]) : 4;
        for (int round = 1; round <= 3; round++) {
            AtomicLong atomic = new AtomicLong();
            long msAtomic = time(threads, () -> { for (int i = 0; i < PER_THREAD; i++) atomic.incrementAndGet(); });
            LongAdder adder = new LongAdder();
            long msAdder = time(threads, () -> { for (int i = 0; i < PER_THREAD; i++) adder.increment(); });
            System.out.printf("round %d: AtomicLong %,5d ms (%,d)   LongAdder %,5d ms (%,d)%n",
                    round, msAtomic, atomic.get(), msAdder, adder.sum());
        }
    }
}

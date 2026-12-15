package workbench.concurrency.l08;

import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/** 8 threads each count 2,000,000 deposits: on one AtomicLong, then on a LongAdder. -Pargs=1 uses 1 thread. */
public class AdderVsAtomic {
    static long time(int threads, Runnable perThreadWork) throws InterruptedException {
        Thread[] ts = new Thread[threads];
        for (int i = 0; i < ts.length; i++) ts[i] = new Thread(perThreadWork);
        long t0 = System.nanoTime();
        for (Thread t : ts) t.start();
        for (Thread t : ts) t.join();
        return (System.nanoTime() - t0) / 1_000_000;
    }

    public static void main(String[] args) throws InterruptedException {
        int threads = args.length > 0 ? Integer.parseInt(args[0]) : 8;
        int n = 2_000_000;
        System.out.println("threads: " + threads);
        for (int round = 1; round <= 3; round++) {
            AtomicLong atomic = new AtomicLong();
            LongAdder adder = new LongAdder();
            long a = time(threads, () -> { for (int i = 0; i < n; i++) atomic.incrementAndGet(); });
            long b = time(threads, () -> { for (int i = 0; i < n; i++) adder.increment(); });
            System.out.printf("round %d: AtomicLong %,d in %4d ms   LongAdder %,d in %4d ms%n",
                    round, atomic.get(), a, adder.sum(), b);
        }
    }
}

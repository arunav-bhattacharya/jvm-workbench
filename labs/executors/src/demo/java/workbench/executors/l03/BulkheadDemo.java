package workbench.executors.l03;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/**
 * Order history pages (10 ms each) and card payments share one pool of 8 threads, and the bank
 * takes 500 ms for each payment. The first run has no limit for the calls to the bank. The second
 * run lets 4 payments call the bank at the same time, and refuses the others at once.
 */
public class BulkheadDemo {
    public static void main(String[] args) throws Exception {
        System.out.println("one pool of 8 threads: 100 history pages of 10 ms, and 40 payments that wait 500 ms for the bank");
        run("no limit for the bank", null);
        run("4 permits for the bank", new Semaphore(4));
    }

    static void run(String name, Semaphore bank) throws Exception {
        LongAdder fast = new LongAdder(), paid = new LongAdder(), refused = new LongAdder();
        AtomicLong slowest = new AtomicLong();
        try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
            for (int tick = 0; tick < 200; tick++) {        // 200 ticks of 5 ms: about 1 second of traffic
                if (tick % 2 == 0) {                        // a history page each 10 ms
                    long arrived = System.nanoTime();
                    pool.execute(() -> {
                        sleep(10);
                        long ms = (System.nanoTime() - arrived) / 1_000_000;
                        if (ms < 50) fast.increment();
                        slowest.accumulateAndGet(ms, Math::max);
                    });
                }
                if (tick % 5 == 0) {                        // a payment each 25 ms
                    pool.execute(() -> {
                        if (bank != null && !bank.tryAcquire()) {   // the wall: no permit, so fail at once
                            refused.increment();
                            return;
                        }
                        try {
                            sleep(500);                     // the call to the slow bank
                            paid.increment();
                        } finally {
                            if (bank != null) bank.release();
                        }
                    });
                }
                sleep(5);
            }
        }
        System.out.printf("%-23s history pages under 50 ms: %3d of 100, slowest %,5d ms | payments: %2d paid, %2d refused%n",
                name + ":", fast.sum(), slowest.get(), paid.sum(), refused.sum());
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

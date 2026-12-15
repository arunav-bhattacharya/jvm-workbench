package workbench.concurrency.l10;

import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 20 threads each make one call of 120 ms to the bank. A Semaphore limits the calls that run at the same time.
 *   no argument:   5 permits
 *   -Pargs=20:     20 permits, so no call waits
 */
public class SemaphoreDemo {
    public static void main(String[] args) throws InterruptedException {
        int permits = args.length > 0 ? Integer.parseInt(args[0]) : 5;
        Semaphore bank = new Semaphore(permits);
        AtomicInteger inFlight = new AtomicInteger(), peak = new AtomicInteger();
        Thread[] requests = new Thread[20];
        long t0 = System.nanoTime();
        for (int i = 0; i < requests.length; i++) {
            requests[i] = new Thread(() -> {
                try {
                    bank.acquire();                                    // before the try
                    try {
                        peak.accumulateAndGet(inFlight.incrementAndGet(), Math::max);
                        Thread.sleep(120);                             // the call to the bank
                        inFlight.decrementAndGet();
                    } finally {
                        bank.release();
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            });
            requests[i].start();
        }
        for (Thread t : requests) t.join();
        System.out.printf("%d permits: 20 calls, most calls at one time %d, took %d ms%n",
                permits, peak.get(), (System.nanoTime() - t0) / 1_000_000);
    }
}

package workbench.concurrency.l10;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * A Semaphore of 5 permits. 5 calls hold the permits, and 3 more callers wait. The 3 callers are cancelled
 * with interrupt() while they wait. Then 20 new calls run.
 *   no argument:    acquire() is in the try block, so the finally block releases a permit that the caller did not take
 *   -Pargs=fixed:   acquire() is before the try block
 */
public class PermitLeak {
    static final Semaphore bank = new Semaphore(5);
    static boolean fixed;

    static void call(Runnable work) throws InterruptedException {
        if (fixed) {
            bank.acquire();                                            // an interrupt here releases nothing
            try { work.run(); } finally { bank.release(); }
        } else {
            try {
                bank.acquire();                                        // an interrupt here goes to the finally block
                work.run();
            } finally {
                bank.release();
            }
        }
    }

    static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    static Thread start(Runnable work) {
        Thread t = new Thread(() -> {
            try { call(work); } catch (InterruptedException e) { /* the caller was cancelled */ }
        });
        t.start();
        return t;
    }

    public static void main(String[] args) throws InterruptedException {
        fixed = args.length > 0 && args[0].equals("fixed");
        System.out.println("permits at the start: " + bank.availablePermits());

        CountDownLatch inside = new CountDownLatch(5), done = new CountDownLatch(1);
        Thread[] holders = new Thread[5];
        for (int i = 0; i < 5; i++) {
            holders[i] = start(() -> {
                inside.countDown();
                try { done.await(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            });
        }
        inside.await();                                                // 5 calls hold the 5 permits

        Thread[] waiters = new Thread[3];
        for (int i = 0; i < 3; i++) waiters[i] = start(() -> { });
        while (bank.getQueueLength() < 3) Thread.onSpinWait();         // the 3 callers wait in acquire()
        for (Thread t : waiters) t.interrupt();                        // cancel them
        for (Thread t : waiters) t.join();
        done.countDown();
        for (Thread t : holders) t.join();
        System.out.println("permits after 3 cancelled callers: " + bank.availablePermits());

        AtomicInteger inFlight = new AtomicInteger(), peak = new AtomicInteger();
        Thread[] calls = new Thread[20];
        for (int i = 0; i < 20; i++) {
            calls[i] = start(() -> {
                peak.accumulateAndGet(inFlight.incrementAndGet(), Math::max);
                sleep(120);                                            // the call to the bank
                inFlight.decrementAndGet();
            });
        }
        for (Thread t : calls) t.join();
        System.out.println("20 new calls, most calls at one time: " + peak.get());

        Semaphore stray = new Semaphore(5);
        stray.release();                                               // this thread took no permit
        System.out.println("new Semaphore(5), then one release() with no acquire(): " + stray.availablePermits() + " permits");
    }
}

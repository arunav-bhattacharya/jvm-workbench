package workbench.vthreads.l03;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Two mistakes that remove the limit of a Semaphore(20), and neither one throws an error.
 * Case 1 is the correct code. Case 2 makes a new semaphore for each order. Case 3 calls
 * acquire() inside the try, and then interrupts 5 threads that wait.
 *
 * <p>Arg: the number of threads that wait in case 3. Default: 5.
 */
public class LimitMistakesDemo {
    static final int ORDERS = 1_000;
    static final AtomicInteger inside = new AtomicInteger();
    static final AtomicInteger peak = new AtomicInteger();

    /** The fake database: a save sleeps 10 ms, and the counters record the most saves at one time. */
    static void save() throws InterruptedException {
        peak.accumulateAndGet(inside.incrementAndGet(), Math::max);
        try {
            Thread.sleep(10);
        } finally {
            inside.decrementAndGet();
        }
    }

    static void saveWith(Semaphore limit) {
        try {
            limit.acquire();
            try {
                save();
            } finally {
                limit.release();
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    static int peakOf(Runnable order) {
        inside.set(0);
        peak.set(0);
        try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < ORDERS; i++) perTask.execute(order);
        }
        return peak.get();
    }

    public static void main(String[] args) throws Exception {
        int interrupts = args.length > 0 ? Integer.parseInt(args[0]) : 5;

        // 1. correct: one semaphore, and all orders share it
        Semaphore shared = new Semaphore(20);
        System.out.printf("one shared Semaphore(20):          most saves at one time: %,d%n",
                peakOf(() -> saveWith(shared)));

        // 2. mistake: each order makes its own semaphore, so no order waits
        System.out.printf("new Semaphore(20) for each order:  most saves at one time: %,d%n",
                peakOf(() -> saveWith(new Semaphore(20))));

        // 3. mistake: acquire() inside the try. A thread that did not get a permit releases one.
        Semaphore limit = new Semaphore(20);
        limit.acquire(20);                               // all permits are out, so each new thread waits
        List<Thread> waiters = new ArrayList<>();
        for (int i = 0; i < interrupts; i++) {
            waiters.add(Thread.ofVirtual().start(() -> {
                try {
                    limit.acquire();                     // wrong place: the finally runs also when this throws
                    save();
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                } finally {
                    limit.release();
                }
            }));
        }
        while (limit.getQueueLength() < interrupts) Thread.sleep(1);
        for (Thread t : waiters) t.interrupt();          // for example, a request timeout
        for (Thread t : waiters) t.join();
        limit.release(20);
        System.out.printf("acquire() inside the try:          permits after %d interrupts: %d (started with 20)%n",
                interrupts, limit.availablePermits());
    }
}

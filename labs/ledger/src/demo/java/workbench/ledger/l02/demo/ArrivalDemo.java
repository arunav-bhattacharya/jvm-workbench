package workbench.ledger.l02.demo;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;
import java.util.concurrent.locks.LockSupport;

/**
 * Transfers arrive at 1,600 a second for 3 seconds, and each one waits 5 ms for the journal.
 * Args: the number of threads (default 8), then the queue capacity (default 80, 0 = no limit).
 */
public class ArrivalDemo {
    public static void main(String[] args) throws InterruptedException {
        int threads = args.length > 0 ? Integer.parseInt(args[0]) : 8;
        int capacity = args.length > 1 ? Integer.parseInt(args[1]) : 80;
        int perSecond = 1_600, total = perSecond * 3;
        AtomicInteger refused = new AtomicInteger();
        LongAdder onThread = new LongAdder();                          // nanoseconds that the tasks held a thread
        AtomicLong longestWait = new AtomicLong();                     // nanoseconds in the queue
        ThreadPoolExecutor pool = new ThreadPoolExecutor(threads, threads, 0, TimeUnit.MILLISECONDS,
                capacity == 0 ? new LinkedBlockingQueue<>() : new ArrayBlockingQueue<>(capacity),
                Thread.ofPlatform().name("ledger-", 0).factory(),
                (task, p) -> {
                    refused.incrementAndGet();
                    throw new RejectedExecutionException("ledger pool full");
                });
        pool.prestartAllCoreThreads();
        int accepted = 0;
        long t0 = System.nanoTime(), gap = 1_000_000_000L / perSecond;
        for (int i = 0; i < total; i++) {
            while (System.nanoTime() < t0 + i * gap) LockSupport.parkNanos(50_000);   // one transfer each 625 microseconds
            long sent = System.nanoTime();
            try {
                pool.execute(() -> {
                    long start = System.nanoTime();
                    longestWait.accumulateAndGet(start - sent, Math::max);
                    sleep(5);                                          // the journal write
                    onThread.add(System.nanoTime() - start);
                });
                accepted++;
            } catch (RejectedExecutionException e) {
                // a web server answers "busy, try again" here
            }
        }
        int queuedAtEnd = pool.getQueue().size();
        pool.shutdown();
        pool.awaitTermination(60, TimeUnit.SECONDS);
        System.out.printf("%d threads, queue %s: accepted %,d, refused %,d, in the queue at the end %,d%n",
                threads, capacity == 0 ? "with no limit" : "of " + capacity, accepted, refused.get(), queuedAtEnd);
        System.out.printf("time on a thread %.1f ms, longest wait in the queue %d ms%n",
                onThread.sum() / 1e6 / accepted, longestWait.get() / 1_000_000);
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

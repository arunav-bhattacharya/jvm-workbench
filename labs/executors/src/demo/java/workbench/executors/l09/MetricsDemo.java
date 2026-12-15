package workbench.executors.l09;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/**
 * 10 tasks of 300 ms arrive at a pool of 2 threads with a queue of 4. The board shows the numbers of the pool.
 * Args: [nolimit] gives the pool a queue with no limit.
 */
public class MetricsDemo {
    public static void main(String[] args) throws InterruptedException {
        boolean noLimit = args.length > 0 && args[0].equals("nolimit");
        LongAdder rejected = new LongAdder();
        AtomicLong longestWait = new AtomicLong();                         // the longest time of a task in the queue
        BlockingQueue<Runnable> queue = noLimit ? new LinkedBlockingQueue<>() : new ArrayBlockingQueue<>(4);
        ThreadPoolExecutor pool = new ThreadPoolExecutor(2, 2, 0, TimeUnit.MILLISECONDS, queue,
                Thread.ofPlatform().name("orders-", 0).factory(),
                (task, executor) -> {
                    rejected.increment();                                  // count it, then fail as AbortPolicy does
                    throw new RejectedExecutionException("orders pool full");
                });

        int accepted = 0;
        for (int i = 0; i < 10; i++) {
            long submitted = System.nanoTime();                            // on the thread of the caller
            try {
                pool.execute(() -> {
                    longestWait.accumulateAndGet((System.nanoTime() - submitted) / 1_000_000, Math::max);   // on the worker
                    sleep(300);
                });
                accepted++;
            } catch (RejectedExecutionException e) {
                // the caller gets its answer now: come back later
            }
        }
        System.out.println("  ms  threads  active  queued  done  rejected");
        long t0 = System.nanoTime();
        boolean last = false;
        while (!last) {
            last = pool.getCompletedTaskCount() == accepted;               // one more row after the last task
            System.out.printf("%4d  %7d  %6d  %6d  %4d  %8d%n", (System.nanoTime() - t0) / 1_000_000,
                    pool.getPoolSize(), pool.getActiveCount(), pool.getQueue().size(),
                    pool.getCompletedTaskCount(), rejected.sum());
            sleep(200);
        }
        System.out.println("longest time in the queue: " + longestWait.get() + " ms");
        pool.shutdown();
        pool.awaitTermination(5, TimeUnit.SECONDS);
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

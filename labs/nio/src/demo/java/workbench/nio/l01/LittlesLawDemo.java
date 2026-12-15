package workbench.nio.l01;

import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.SynchronousQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Little's law on a thread pool: requests in service = requests each second x seconds for each request.
 * A request here is only a sleep, as a thread that waits for a slow service.
 * Args: [requests each second] [ms for each request] [pool size, 0 = a new thread when no thread is free]
 * With no args, it runs three cases.
 */
public class LittlesLawDemo {
    public static void main(String[] args) throws Exception {
        if (args.length == 3) {
            run(Integer.parseInt(args[0]), Integer.parseInt(args[1]), Integer.parseInt(args[2]));
        } else {
            run(800, 150, 0);     // a usual day
            run(800, 630, 0);     // the slow service has a bad day
            run(800, 630, 200);   // the bad day with a pool of 200 threads
        }
    }

    static void run(int perSecond, int ms, int poolSize) throws Exception {
        ThreadPoolExecutor pool = poolSize == 0
                ? new ThreadPoolExecutor(0, Integer.MAX_VALUE, 60, TimeUnit.SECONDS, new SynchronousQueue<>())
                : new ThreadPoolExecutor(poolSize, poolSize, 0, TimeUnit.SECONDS, new LinkedBlockingQueue<>());
        AtomicInteger inService = new AtomicInteger();
        ScheduledExecutorService arrivals = Executors.newSingleThreadScheduledExecutor();
        arrivals.scheduleAtFixedRate(() -> pool.execute(() -> {
            inService.incrementAndGet();
            try {
                Thread.sleep(ms);                       // the thread waits; it does no work
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                inService.decrementAndGet();
            }
        }), 0, 1_000_000 / perSecond, TimeUnit.MICROSECONDS);

        long t0 = System.nanoTime();
        Thread.sleep(1_000);                            // let the pool fill
        long sum = 0;
        int samples = 200;
        for (int i = 0; i < samples; i++) {             // 2 seconds, one sample each 10 ms
            sum += inService.get();
            Thread.sleep(10);
        }
        arrivals.shutdownNow();
        System.out.printf("%d requests/s x %d ms = %d by Little's law. %s: %d in service (average), %d threads, %,d in the queue after %.1f s%n",
                perSecond, ms, perSecond * ms / 1_000,
                poolSize == 0 ? "No limit" : "Pool of " + poolSize,
                Math.round((double) sum / samples), pool.getLargestPoolSize(), pool.getQueue().size(),
                (System.nanoTime() - t0) / 1e9);
        pool.shutdownNow();
    }
}

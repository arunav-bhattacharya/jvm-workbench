package workbench.executors.l05;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;

/** One task that runs one time, one at a fixed rate and one with a fixed delay. Each run takes 40 ms. */
public class ThreeWaysDemo {
    static long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    /** A task that writes the time of its start, and then works for 40 ms. */
    static Runnable task(List<Long> starts, CountDownLatch fiveRuns) {
        return () -> {
            starts.add(ms());
            try { Thread.sleep(40); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            fiveRuns.countDown();
        };
    }

    public static void main(String[] args) throws Exception {
        ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(3);   // a thread for each task
        List<Long> once = new CopyOnWriteArrayList<>(), rate = new CopyOnWriteArrayList<>(), delay = new CopyOnWriteArrayList<>();
        CountDownLatch rateRuns = new CountDownLatch(5), delayRuns = new CountDownLatch(5);

        t0 = System.nanoTime();
        scheduler.schedule(task(once, new CountDownLatch(1)), 250, TimeUnit.MILLISECONDS);
        ScheduledFuture<?> r = scheduler.scheduleAtFixedRate(task(rate, rateRuns), 0, 100, TimeUnit.MILLISECONDS);
        ScheduledFuture<?> d = scheduler.scheduleWithFixedDelay(task(delay, delayRuns), 0, 100, TimeUnit.MILLISECONDS);

        rateRuns.await();
        r.cancel(false);
        delayRuns.await();
        d.cancel(false);
        scheduler.shutdown();
        System.out.println("schedule, after 250 ms:           started at " + once + " ms");
        System.out.println("scheduleAtFixedRate, 100 ms:      started at " + rate.subList(0, 5) + " ms");
        System.out.println("scheduleWithFixedDelay, 100 ms:   started at " + delay.subList(0, 5) + " ms");
    }
}

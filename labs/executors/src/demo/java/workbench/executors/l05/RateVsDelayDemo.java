package workbench.executors.l05;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;

/** A schedule of 100 ms where run 2 takes 250 ms. Default: fixed rate. Pass "delay" for fixed delay. */
public class RateVsDelayDemo {
    public static void main(String[] args) throws Exception {
        boolean delay = args.length > 0 && args[0].equals("delay");
        ScheduledExecutorService scheduler = Executors.newSingleThreadScheduledExecutor();
        List<Long> starts = new CopyOnWriteArrayList<>();   // the demo prints after the last run: a print costs time
        CountDownLatch sevenRuns = new CountDownLatch(7);
        long t0 = System.nanoTime();
        Runnable sync = () -> {
            starts.add((System.nanoTime() - t0) / 1_000_000);
            long work = starts.size() == 2 ? 250 : 10;       // run 2 is slow: the rate service took its time
            try { Thread.sleep(work); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            sevenRuns.countDown();
        };
        ScheduledFuture<?> f = delay
                ? scheduler.scheduleWithFixedDelay(sync, 0, 100, TimeUnit.MILLISECONDS)
                : scheduler.scheduleAtFixedRate(sync, 0, 100, TimeUnit.MILLISECONDS);
        sevenRuns.await();
        f.cancel(false);
        scheduler.shutdown();
        System.out.println(delay ? "scheduleWithFixedDelay, 100 ms" : "scheduleAtFixedRate, 100 ms");
        for (int n = 1; n <= 7; n++) {
            System.out.printf("run %d started at %4d ms, took %3d ms%n", n, starts.get(n - 1), n == 2 ? 250 : 10);
        }
    }
}

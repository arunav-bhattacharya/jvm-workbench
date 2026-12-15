package workbench.executors.l05;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/** A heartbeat each 100 ms and one report of 450 ms on the same scheduler. Pass 2 for two threads. */
public class SharedThreadDemo {
    public static void main(String[] args) throws Exception {
        int threads = args.length > 0 ? Integer.parseInt(args[0]) : 1;
        ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(threads);
        List<Long> beats = new CopyOnWriteArrayList<>();
        long t0 = System.nanoTime();

        scheduler.scheduleAtFixedRate(() -> beats.add((System.nanoTime() - t0) / 1_000_000), 0, 100, TimeUnit.MILLISECONDS);
        scheduler.schedule(() -> {
            long start = (System.nanoTime() - t0) / 1_000_000;
            try { Thread.sleep(450); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            System.out.println("report:     from " + start + " to " + (System.nanoTime() - t0) / 1_000_000 + " ms");
        }, 150, TimeUnit.MILLISECONDS);

        Thread.sleep(950);
        scheduler.shutdownNow();
        long longest = 0;
        for (int i = 1; i < beats.size(); i++) longest = Math.max(longest, beats.get(i) - beats.get(i - 1));
        System.out.println("threads:    " + threads);
        System.out.println("heartbeats: " + beats + " ms");
        System.out.println("longest time with no heartbeat: " + longest + " ms");
    }
}

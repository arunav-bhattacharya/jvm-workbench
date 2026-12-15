package workbench.executors.l05;

import java.util.List;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** What stays in a scheduler after cancel(), after shutdown() and after shutdownNow(). */
public class StopScheduleDemo {
    static void cancelOne(boolean removeOnCancel) {
        ScheduledThreadPoolExecutor scheduler = new ScheduledThreadPoolExecutor(1);
        scheduler.setRemoveOnCancelPolicy(removeOnCancel);
        ScheduledFuture<?> drop = scheduler.schedule(() -> {}, 15, TimeUnit.MINUTES);   // drop a reservation
        drop.cancel(false);
        System.out.println("cancel, removeOnCancel=" + removeOnCancel + ": tasks in the queue = " + scheduler.getQueue().size());
        scheduler.shutdownNow();
    }

    static void stop(boolean now) throws InterruptedException {
        ScheduledThreadPoolExecutor scheduler = new ScheduledThreadPoolExecutor(1);
        AtomicInteger beats = new AtomicInteger();
        long t0 = System.nanoTime();
        long[] onceAt = {-1};
        scheduler.scheduleAtFixedRate(beats::incrementAndGet, 0, 100, TimeUnit.MILLISECONDS);
        scheduler.schedule(() -> { onceAt[0] = (System.nanoTime() - t0) / 1_000_000; }, 300, TimeUnit.MILLISECONDS);

        Thread.sleep(150);
        int before = beats.get();
        if (now) {
            List<Runnable> returned = scheduler.shutdownNow();
            System.out.println("shutdownNow() at 150 ms: it returned " + returned.size() + " tasks");
        } else {
            scheduler.shutdown();
            System.out.println("shutdown() at 150 ms");
        }
        boolean ended = scheduler.awaitTermination(2, TimeUnit.SECONDS);
        long endedAt = (System.nanoTime() - t0) / 1_000_000;
        System.out.println("  repeating task: " + before + " runs before, " + (beats.get() - before) + " runs after");
        System.out.println("  one-time task, due at 300 ms: " + (onceAt[0] < 0 ? "did not run" : "ran at " + onceAt[0] + " ms"));
        System.out.println("  awaitTermination returned " + ended + " at " + endedAt + " ms");
    }

    public static void main(String[] args) throws Exception {
        cancelOne(false);
        cancelOne(true);
        stop(false);
        stop(true);
    }
}

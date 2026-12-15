// Java equivalent of OwnedScope.kt: the class owns an executor and shuts it down.
// shutdownNow() interrupts each task and returns at once. awaitTermination() waits for the tasks.
// No argument: shutdownNow() and awaitTermination(). "cancel": shutdownNow() only.
// "burn": one task fails. An executor has no parent job, so the other tasks and the pool go on.
package workbench.coroutines.l03;

import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

public class OwnedScopeJava {
    static long t0;
    static void log(String msg) { System.out.printf("[%4d ms] %s%n", (System.nanoTime() - t0) / 1_000_000, msg); }

    /** A small oven that owns an executor. Each tray is a task of that executor. */
    static final class SmallOven {
        private final ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();   // 1. the pool that the class owns
        private final AtomicInteger inOven = new AtomicInteger();

        Future<?> put(String tray) {                                                        // 2. each tray is a task
            inOven.incrementAndGet();
            return pool.submit(() -> {
                try {
                    if (tray.equals("burnt tray")) { Thread.sleep(50); throw new IllegalStateException(tray + " burned"); }
                    Thread.sleep(10_000);
                    log(tray + ": baked");
                } catch (InterruptedException e) {
                    // the oven was switched off
                } finally {
                    sleepQuietly(50);                                                       // the cleanup takes 50 ms
                    log(tray + ": out of the oven");
                    inOven.decrementAndGet();
                }
            });
        }

        int inOven() { return inOven.get(); }
        boolean isOn() { return !pool.isShutdown(); }

        void switchOffNoWait() { pool.shutdownNow(); }                                      // returns at once

        void switchOff() throws InterruptedException {                                      // 3. interrupt all, and wait
            pool.shutdownNow();
            pool.awaitTermination(30, TimeUnit.SECONDS);
        }
    }

    static void sleepQuietly(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    public static void main(String[] args) throws InterruptedException {
        boolean noWait = args.length > 0 && args[0].equals("cancel");
        SmallOven oven = new SmallOven();
        t0 = System.nanoTime();
        if (args.length > 0 && args[0].equals("burn")) {
            oven.put("tray1");
            oven.put("burnt tray");
            Thread.sleep(200);
            log("the oven is on: " + oven.isOn() + ", in the oven: " + oven.inOven());
            Future<?> late = oven.put("late tray");
            log("late tray: isCancelled=" + late.isCancelled());
            oven.switchOff();
            return;
        }
        List.of("tray1", "tray2", "tray3").forEach(oven::put);
        Thread.sleep(100);
        log("in the oven: " + oven.inOven());
        if (noWait) oven.switchOffNoWait(); else oven.switchOff();
        log("switch-off returned, in the oven: " + oven.inOven());
        Thread.sleep(200);
        log("main done, in the oven: " + oven.inOven());
    }
}

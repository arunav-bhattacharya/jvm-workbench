// Java equivalent of PantryWatch.kt: a check each 30 ms on a scheduler.
// No argument: a static scheduler that no code shuts down. "owned": the watcher owns its scheduler,
// and close() stops it. The app closes its database at 100 ms.
package workbench.coroutines.l03;

import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

public class PantryWatchJava {
    static long t0;
    static void log(String msg) { System.out.printf("[%4d ms] %s%n", (System.nanoTime() - t0) / 1_000_000, msg); }

    /** The pantry of the worked example. The second check fails. */
    static final class Pantry {
        volatile boolean open = true;
        final AtomicInteger checks = new AtomicInteger();
        void refresh() {
            int n = checks.incrementAndGet();
            if (n == 2) throw new IllegalStateException("pantry check 2 failed");
            log("pantry check " + n + ", the database is " + (open ? "open" : "CLOSED"));
        }
    }

    static void check(Pantry pantry) {
        try { pantry.refresh(); }
        catch (Exception e) { log("warning: " + e.getMessage()); }   // an exception that leaves the task stops the schedule
    }

    /** The bug: a static scheduler with no shutdown. */
    static final class LeakyPantryWatcher {
        private static final ScheduledExecutorService SHARED =
            Executors.newScheduledThreadPool(1, r -> { Thread t = new Thread(r, "shared"); t.setDaemon(true); return t; });
        private final Pantry pantry;
        LeakyPantryWatcher(Pantry pantry) { this.pantry = pantry; }
        void start() { SHARED.scheduleWithFixedDelay(() -> check(pantry), 0, 30, TimeUnit.MILLISECONDS); }
    }

    /** The correction: the instance owns its scheduler, and close() stops it. */
    static final class PantryWatcher implements AutoCloseable {
        private final Pantry pantry;
        // 1. the instance owns its scheduler
        private final ScheduledExecutorService scheduler =
            Executors.newSingleThreadScheduledExecutor(Thread.ofPlatform().name("pantry-watcher").factory());
        PantryWatcher(Pantry pantry) { this.pantry = pantry; }
        // 2. the check is a task of the scheduler of this instance
        void start() { scheduler.scheduleWithFixedDelay(() -> check(pantry), 0, 30, TimeUnit.MILLISECONDS); }
        // 3. stop the scheduler at a real end of life
        @Override public void close() { scheduler.shutdownNow(); }
    }

    public static void main(String[] args) throws InterruptedException {
        boolean owned = args.length > 0 && args[0].equals("owned");
        Pantry pantry = new Pantry();
        t0 = System.nanoTime();
        PantryWatcher watcher = owned ? new PantryWatcher(pantry) : null;
        if (watcher != null) watcher.start(); else new LeakyPantryWatcher(pantry).start();
        Thread.sleep(100);
        if (watcher != null) watcher.close();
        pantry.open = false;
        int before = pantry.checks.get();
        log("the app closed its database after " + before + " checks");
        Thread.sleep(100);
        log("checks in the 100 ms after that: " + (pantry.checks.get() - before));
    }
}

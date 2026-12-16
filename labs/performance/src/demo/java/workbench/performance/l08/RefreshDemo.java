package workbench.performance.l08;

import java.util.concurrent.atomic.AtomicInteger;

/** The repair: how many reports do four workers write while one refresh waits 1 second for the document store? */
public class RefreshDemo {
    static final Object catalog = new Object();

    static void askStore() {                                          // the slow call
        try { Thread.sleep(1_000); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    static void refreshWithLock() {
        synchronized (catalog) { askStore(); }                        // all reports wait for the store
    }

    static void refreshThenLock() {
        askStore();                                                   // no lock here
        synchronized (catalog) { /* put the new list in */ }
    }

    static int reportsDuring(Runnable refresh) throws InterruptedException {
        AtomicInteger written = new AtomicInteger();
        Thread refresher = Thread.ofPlatform().name("catalog-refresh").start(refresh);
        Thread.sleep(100);                                            // the refresh waits for the store now
        for (int w = 1; w <= 4; w++) Thread.ofPlatform().daemon().name("report-worker-" + w).start(() -> {
            while (refresher.isAlive()) {
                synchronized (catalog) { if (refresher.isAlive()) written.incrementAndGet(); }
                try { Thread.sleep(10); } catch (InterruptedException e) { return; }
            }
        });
        Thread.sleep(800);                                            // the refresh still waits
        int n = written.get();
        refresher.join();
        return n;
    }

    public static void main(String[] args) throws InterruptedException {
        System.out.println("store call inside the lock:  " + reportsDuring(RefreshDemo::refreshWithLock) + " reports");
        System.out.println("store call outside the lock: " + reportsDuring(RefreshDemo::refreshThenLock) + " reports");
    }
}

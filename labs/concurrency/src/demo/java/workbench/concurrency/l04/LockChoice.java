package workbench.concurrency.l04;

/** Eight threads count 100,000 card declines each. Four counters differ only in the object that they lock on. */
public class LockChoice {
    interface Counter { void recordDecline(); int total(); }

    /** Locks on the Integer that the field points to. Each ++ makes the field point to a new Integer. */
    static class BoxedLock implements Counter {
        private Integer declines = 0;
        public void recordDecline() { synchronized (declines) { declines++; } }
        public int total() { synchronized (declines) { return declines; } }
    }

    /** Locks on a new object in each call, so no two threads ask for the same lock. */
    static class FreshLock implements Counter {
        private int declines;
        public void recordDecline() { synchronized (new Object()) { declines++; } }
        public int total() { return declines; }
    }

    /** The count is static, one for all objects, but each object locks on itself. */
    static class LockPerObject implements Counter {
        private static int declines;
        public synchronized void recordDecline() { declines++; }
        public synchronized int total() { return declines; }
    }

    /** One private final lock object for the one count. */
    static class PrivateLock implements Counter {
        private final Object lock = new Object();
        private int declines;
        public void recordDecline() { synchronized (lock) { declines++; } }
        public int total() { synchronized (lock) { return declines; } }
    }

    public static void main(String[] args) throws InterruptedException {
        Counter boxed = new BoxedLock(), fresh = new FreshLock(), good = new PrivateLock();
        Counter[] perThread = new Counter[8];
        for (int i = 0; i < 8; i++) perThread[i] = new LockPerObject();
        count(i -> boxed);
        report("lock on the Integer field:      ", boxed);
        count(i -> fresh);
        report("lock on new Object():           ", fresh);
        count(i -> perThread[i]);
        report("static count, lock on this:     ", perThread[0]);
        count(i -> good);
        report("lock on a private final Object: ", good);
    }

    /** Starts eight threads and waits for them. Thread i uses the counter that pick gives for i. */
    static void count(java.util.function.IntFunction<Counter> pick) throws InterruptedException {
        Thread[] threads = new Thread[8];
        for (int i = 0; i < threads.length; i++) {
            Counter c = pick.apply(i);
            threads[i] = new Thread(() -> { for (int n = 0; n < 100_000; n++) c.recordDecline(); });
            threads[i].start();
        }
        for (Thread t : threads) t.join();
    }

    static void report(String label, Counter c) {
        System.out.printf("%s %,7d of 800,000 declines%n", label, c.total());
    }
}

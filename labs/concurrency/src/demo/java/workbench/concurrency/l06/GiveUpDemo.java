package workbench.concurrency.l06;

import java.lang.management.ManagementFactory;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.locks.ReentrantLock;

/** Two transfers take two ReentrantLocks in opposite orders. -Pargs=lock waits with no limit, -Pargs=norest retries at once. */
public class GiveUpDemo {
    static final ReentrantLock accountA = new ReentrantLock();
    static final ReentrantLock accountB = new ReentrantLock();
    static final AtomicInteger gaveUp = new AtomicInteger();
    static final long start = System.nanoTime();

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "rest";
        Thread t1 = new Thread(() -> move(accountA, accountB, mode), "transfer-A-to-B");
        Thread t2 = new Thread(() -> move(accountB, accountA, mode), "transfer-B-to-A");
        t1.setDaemon(true);                  // daemon, so the JVM can exit after a deadlock
        t2.setDaemon(true);
        t1.start();
        t2.start();
        t1.join(2_000);                      // wait 2 seconds at most
        t2.join(100);
        System.out.printf("%4d ms  attempts that gave up: %d; the threads are %s and %s%n",
                ms(), gaveUp.get(), t1.getState(), t2.getState());
        long[] ids = ManagementFactory.getThreadMXBean().findDeadlockedThreads();
        System.out.println("deadlocked threads: " + (ids == null ? 0 : ids.length));
    }

    static void move(ReentrantLock from, ReentrantLock to, String mode) {
        String me = Thread.currentThread().getName();
        try {
            for (int attempt = 1; ; attempt++) {
                from.lock();
                try {
                    Thread.sleep(5);                           // work that needs only the first account
                    if (mode.equals("lock")) to.lock();        // waits with no limit
                    if (mode.equals("lock") || to.tryLock()) { // tryLock() does not wait: true or false at once
                        try {
                            System.out.printf("%4d ms  %s moved the money in attempt %d%n", ms(), me, attempt);
                            return;
                        } finally {
                            to.unlock();
                        }
                    }
                } finally {
                    from.unlock();                             // no second lock: give the first lock back
                }
                gaveUp.incrementAndGet();
                if (mode.equals("rest")) {
                    System.out.printf("%4d ms  %s gave up in attempt %d%n", ms(), me, attempt);
                    Thread.sleep(ThreadLocalRandom.current().nextLong(1, 20));   // rest for a random time
                }
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    static long ms() {
        return (System.nanoTime() - start) / 1_000_000;
    }
}

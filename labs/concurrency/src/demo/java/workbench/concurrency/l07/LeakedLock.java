package workbench.concurrency.l07;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;

/** A thread throws an exception between lock() and unlock(). Try -Pargs=finally. */
public class LeakedLock {
    static final ReentrantLock lock = new ReentrantLock();
    static final List<String> entries = new ArrayList<>();    // guarded by lock

    public static void main(String[] args) throws InterruptedException {
        boolean withFinally = args.length > 0 && args[0].equals("finally");
        Thread first = new Thread(() -> {
            if (withFinally) postSafe(null); else post(null);  // a bad input: null
        }, "teller-1");
        first.setUncaughtExceptionHandler((t, e) -> System.out.println(t.getName() + " ended with " + e));
        first.start();
        first.join();
        System.out.println("teller-1 is " + first.getState() + ", lock held: " + lock.isLocked());

        Thread second = new Thread(() -> {
            try {
                if (lock.tryLock(1, TimeUnit.SECONDS)) {       // lock() waits here with no end
                    try { System.out.println("teller-2 got the lock"); } finally { lock.unlock(); }
                } else {
                    System.out.println("teller-2 got no lock in 1 second");
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, "teller-2");
        second.start();
        second.join();
    }

    static void post(String entry) {
        lock.lock();
        entries.add(entry.trim());             // throws for null, and the next line does not run
        lock.unlock();
    }

    static void postSafe(String entry) {
        lock.lock();                           // before the try
        try {
            entries.add(entry.trim());
        } finally {
            lock.unlock();                     // runs also when add throws
        }
    }
}

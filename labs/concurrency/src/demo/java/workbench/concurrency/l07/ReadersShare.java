package workbench.concurrency.l07;

import java.util.concurrent.atomic.LongAdder;
import java.util.concurrent.locks.ReentrantLock;
import java.util.concurrent.locks.ReentrantReadWriteLock;
import java.util.concurrent.locks.StampedLock;

/**
 * Eight threads read one exchange rate, with three kinds of lock. No thread writes.
 * Default: each read takes 10 ms in the lock, 25 reads for each thread. -Pargs=fast: each read is one field, for 1 second.
 */
public class ReadersShare {
    static final ReentrantLock plain = new ReentrantLock();
    static final ReentrantReadWriteLock rw = new ReentrantReadWriteLock();
    static final StampedLock stamped = new StampedLock();
    static double eurUsd = 1.08;                          // guarded by the lock of each test
    static volatile boolean stop;

    public static void main(String[] args) throws InterruptedException {
        boolean fast = args.length > 0 && args[0].equals("fast");
        System.out.println(fast ? "8 readers, each read is one field, 1 second"
                                : "8 readers, 25 reads each, each read takes 10 ms in the lock");
        for (String how : new String[] {"ReentrantLock", "read lock", "optimistic read"}) {
            LongAdder reads = new LongAdder();
            Thread[] readers = new Thread[8];
            stop = false;
            long t0 = System.nanoTime();
            for (int i = 0; i < readers.length; i++) {
                readers[i] = new Thread(() -> {
                    long n = 0;
                    while (fast ? !stop : n < 25) {
                        read(how, !fast);
                        n++;
                    }
                    reads.add(n);
                });
                readers[i].start();
            }
            if (fast) {
                Thread.sleep(1_000);
                stop = true;
            }
            for (Thread t : readers) t.join();
            if (fast) System.out.printf("  %-16s %,13d reads%n", how, reads.sum());
            else System.out.printf("  %-16s %,6d ms%n", how, (System.nanoTime() - t0) / 1_000_000);
        }
    }

    static double read(String how, boolean slow) {
        switch (how) {
            case "ReentrantLock":
                plain.lock();                             // one reader at a time
                try { return look(slow); } finally { plain.unlock(); }
            case "read lock":
                rw.readLock().lock();                     // many readers at the same time
                try { return look(slow); } finally { rw.readLock().unlock(); }
            default:
                long stamp = stamped.tryOptimisticRead(); // no lock, only a version number
                double rate = look(slow);
                if (stamped.validate(stamp)) return rate; // no writer came: the value is good
                stamp = stamped.readLock();
                try { return look(slow); } finally { stamped.unlockRead(stamp); }
        }
    }

    static double look(boolean slow) {
        if (slow) {
            try { Thread.sleep(10); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }
        return eurUsd;
    }
}

package workbench.concurrency.l06;

import java.util.concurrent.locks.ReentrantLock;

/** Four tellers take one ReentrantLock in a loop for 2 seconds. Try -Pargs=fair, and -Pargs='default short'. */
public class StarvationDemo {
    static volatile boolean stop;

    public static void main(String[] args) throws InterruptedException {
        boolean fair = args.length > 0 && args[0].equals("fair");
        boolean shortWork = args.length > 1 && args[1].equals("short");
        ReentrantLock lock = new ReentrantLock(fair);          // true: the thread that waited longest is next
        long[] turns = new long[4];
        long[] longestWait = new long[4];
        Thread[] tellers = new Thread[4];
        for (int i = 0; i < tellers.length; i++) {
            int me = i;
            tellers[i] = new Thread(() -> {
                while (!stop) {
                    long asked = System.nanoTime();
                    lock.lock();
                    try {
                        longestWait[me] = Math.max(longestWait[me], System.nanoTime() - asked);
                        turns[me]++;
                        work(shortWork);
                    } finally {
                        lock.unlock();
                    }
                }                                              // no pause: the thread asks for the lock again at once
            }, "teller-" + i);
            tellers[i].start();
        }
        Thread.sleep(2_000);
        stop = true;
        for (Thread t : tellers) t.join();

        long total = turns[0] + turns[1] + turns[2] + turns[3];
        System.out.println((fair ? "fair lock" : "default lock") + ", 2 seconds, 4 threads");
        for (int i = 0; i < tellers.length; i++) {
            System.out.printf("  teller-%d: %,9d turns (%4.1f%%), longest wait %,5d ms%n",
                    i, turns[i], 100.0 * turns[i] / total, longestWait[i] / 1_000_000);
        }
        System.out.printf("  total:    %,9d turns%n", total);
    }

    static void work(boolean shortWork) {
        if (shortWork) {
            for (int k = 0; k < 200; k++) Thread.onSpinWait();  // less than 1 microsecond
        } else {
            try { Thread.sleep(1); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }
    }
}

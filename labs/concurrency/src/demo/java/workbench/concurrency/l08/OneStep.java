package workbench.concurrency.l08;

import java.util.concurrent.atomic.AtomicLong;

/**
 * Eight tellers each add 1,000,000 deposits of 1 cent to one balance, in three ways.
 * While they work, main looks at their states each millisecond and counts the looks with a BLOCKED teller.
 */
public class OneStep {
    static volatile long plain;                               // += on a volatile field: three steps
    static long locked;                                       // guarded by OneStep.class
    static final AtomicLong atomic = new AtomicLong();        // addAndGet: one step

    static synchronized void depositLocked() { locked += 1; }

    public static void main(String[] args) throws InterruptedException {
        run("volatile long, +=", () -> plain += 1, () -> plain);
        run("synchronized", OneStep::depositLocked, () -> locked);
        run("AtomicLong", () -> atomic.addAndGet(1), atomic::get);
    }

    interface Balance { long read(); }

    static void run(String how, Runnable deposit, Balance balance) throws InterruptedException {
        Thread[] tellers = new Thread[8];
        for (int i = 0; i < tellers.length; i++) {
            tellers[i] = new Thread(() -> { for (int n = 0; n < 1_000_000; n++) deposit.run(); });
        }
        long t0 = System.nanoTime();
        for (Thread t : tellers) t.start();
        int looks = 0, looksWithBlocked = 0;
        while (anyAlive(tellers)) {
            looks++;
            if (anyBlocked(tellers)) looksWithBlocked++;
            Thread.sleep(1);
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.printf("%-18s kept %,9d of 8,000,000 in %4d ms   looks with a BLOCKED teller: %d of %d%n",
                how, balance.read(), ms, looksWithBlocked, looks);
    }

    static boolean anyAlive(Thread[] ts) {
        for (Thread t : ts) if (t.isAlive()) return true;
        return false;
    }

    static boolean anyBlocked(Thread[] ts) {
        for (Thread t : ts) if (t.getState() == Thread.State.BLOCKED) return true;
        return false;
    }
}

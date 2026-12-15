package workbench.concurrency.l08;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * An account holds 100. Two threads each try to withdraw 80 at the same time.
 * 200,000 rounds with get() and then addAndGet(), then 200,000 rounds with the check in a compare-and-set loop.
 */
public class OverdrawDemo {
    static final AtomicLong balance = new AtomicLong();
    static volatile int round;                                // a new number starts a round; -1 stops the threads
    static final AtomicInteger done = new AtomicInteger();

    static boolean withdrawTwoCalls(long amount) {
        if (balance.get() >= amount) {                        // check: one atomic call
            balance.addAndGet(-amount);                       // act: a second atomic call
            return true;
        }
        return false;
    }

    static boolean withdrawCas(long amount) {
        while (true) {
            long seen = balance.get();                        // 1. read
            if (seen < amount) return false;                  // 2. decide with that value
            if (balance.compareAndSet(seen, seen - amount)) return true;   // 3. write only if it is still `seen`
        }
    }

    public static void main(String[] args) throws InterruptedException {
        for (boolean cas : new boolean[] {false, true}) {
            round = 0;
            Thread t1 = teller(cas), t2 = teller(cas);
            int overdrawn = 0, rounds = 200_000;
            for (int r = 1; r <= rounds; r++) {
                balance.set(100);
                done.set(0);
                round = r;                                    // the two threads withdraw now
                while (done.get() < 2) Thread.onSpinWait();
                if (balance.get() < 0) overdrawn++;           // -60: the two withdrawals went through
            }
            round = -1;
            t1.join();
            t2.join();
            System.out.printf("%-28s rounds: %,d   rounds that ended at -60: %,d%n",
                    cas ? "check in compareAndSet" : "get(), then addAndGet()", rounds, overdrawn);
        }
    }

    static Thread teller(boolean cas) {
        Thread t = new Thread(() -> {
            int seen = 0;
            while (true) {
                while (round == seen) Thread.onSpinWait();    // wait for the next round
                seen = round;
                if (seen < 0) return;
                if (cas) withdrawCas(80); else withdrawTwoCalls(80);
                done.incrementAndGet();
            }
        });
        t.start();
        return t;
    }
}

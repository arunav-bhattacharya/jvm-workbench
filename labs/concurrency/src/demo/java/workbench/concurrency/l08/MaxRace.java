package workbench.concurrency.l08;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * The largest payment of the day is 500. Thread 1 reports 900 and thread 2 reports 700 at the same time.
 * 200,000 rounds with a volatile field, then 200,000 rounds with a compare-and-set loop.
 */
public class MaxRace {
    static volatile long max;                                 // version 1
    static final AtomicLong atomicMax = new AtomicLong();     // version 2
    static volatile int round;                                // a new number starts a round; -1 stops the threads
    static final AtomicInteger done = new AtomicInteger();

    static void offer(long amount) {
        if (amount > max) max = amount;                       // read, decide, then write with no check
    }

    static void offerCas(long amount) {
        long prev;
        do {
            prev = atomicMax.get();                           // 1. read
            if (amount <= prev) return;                       // 2. decide: nothing to do
        } while (!atomicMax.compareAndSet(prev, amount));     // 3. write only if the value is still prev
    }

    public static void main(String[] args) throws InterruptedException {
        for (boolean cas : new boolean[] {false, true}) {
            round = 0;
            Thread t1 = reporter(900, cas), t2 = reporter(700, cas);
            int wrong = 0, rounds = 200_000;
            for (int r = 1; r <= rounds; r++) {
                max = 500;
                atomicMax.set(500);
                done.set(0);
                round = r;                                    // the two threads report now
                while (done.get() < 2) Thread.onSpinWait();
                if ((cas ? atomicMax.get() : max) != 900) wrong++;
            }
            round = -1;
            t1.join();
            t2.join();
            System.out.printf("%-22s rounds: %,d   rounds that ended with 700: %,d%n",
                    cas ? "compare-and-set loop" : "volatile field", rounds, wrong);
        }
    }

    static Thread reporter(long amount, boolean cas) {
        Thread t = new Thread(() -> {
            int seen = 0;
            while (true) {
                while (round == seen) Thread.onSpinWait();    // wait for the next round
                seen = round;
                if (seen < 0) return;
                if (cas) offerCas(amount); else offer(amount);
                done.incrementAndGet();
            }
        });
        t.start();
        return t;
    }
}

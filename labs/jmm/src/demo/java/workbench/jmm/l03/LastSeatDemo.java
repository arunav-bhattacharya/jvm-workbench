package workbench.jmm.l03;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.IntConsumer;

/**
 * A tour has one seat left, and two threads try to sell it. One class keeps its two fields volatile.
 * The other class keeps them plain and does the check and the sale under one lock.
 * Counts the tours that sold the last seat two times.
 */
public class LastSeatDemo {
    static final int SEAT_LEFT = 1, FULL = 2;

    static final class VolatileTour {
        volatile int status = SEAT_LEFT;
        volatile int sold;

        void sell() {
            if (status != SEAT_LEFT) return;   // check
            sold = sold + 1;                   // act: a read, an add and a write
            status = FULL;
        }
    }

    static final class LockedTour {
        private int status = SEAT_LEFT;   // guarded by this
        private int sold;                 // guarded by this

        synchronized void sell() {        // the check and the sale are one step for other threads
            if (status != SEAT_LEFT) return;
            sold = sold + 1;
            status = FULL;
        }

        synchronized int sold() { return sold; }
    }

    static final int TRIALS = 1 << 19;
    static final int BATCH = 32;

    public static void main(String[] args) throws InterruptedException {
        for (int run = 1; run <= 3; run++) {
            System.out.printf("run %d: the last seat sold two times in %,7d tours with volatile fields, %,d with a lock (of %,d)%n",
                    run, volatileTours(), lockedTours(), TRIALS);
        }
    }

    static int volatileTours() throws InterruptedException {
        VolatileTour[] t = new VolatileTour[TRIALS];
        for (int i = 0; i < TRIALS; i++) t[i] = new VolatileTour();
        race(i -> t[i].sell(), i -> t[i].sell());
        int twice = 0;
        for (VolatileTour tour : t) if (tour.sold == 2) twice++;
        return twice;
    }

    static int lockedTours() throws InterruptedException {
        LockedTour[] t = new LockedTour[TRIALS];
        for (int i = 0; i < TRIALS; i++) t[i] = new LockedTour();
        race(i -> t[i].sell(), i -> t[i].sell());
        int twice = 0;
        for (LockedTour tour : t) if (tour.sold() == 2) twice++;
        return twice;
    }

    // Runs a(i) and b(i) for every trial on two threads, in lockstep batches so they overlap.
    static void race(IntConsumer a, IntConsumer b) throws InterruptedException {
        AtomicInteger doneA = new AtomicInteger(), doneB = new AtomicInteger();
        Thread ta = new Thread(() -> runSide(a, doneA, doneB));
        Thread tb = new Thread(() -> runSide(b, doneB, doneA));
        ta.start(); tb.start();
        ta.join(); tb.join();
    }

    static void runSide(IntConsumer side, AtomicInteger mine, AtomicInteger other) {
        for (int batch = 0; batch < TRIALS / BATCH; batch++) {
            mine.set(batch);
            while (other.get() < batch) Thread.onSpinWait();
            for (int i = batch * BATCH; i < (batch + 1) * BATCH; i++) side.accept(i);
        }
    }
}

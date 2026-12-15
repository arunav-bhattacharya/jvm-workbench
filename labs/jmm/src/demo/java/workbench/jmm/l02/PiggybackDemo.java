package workbench.jmm.l02;

import java.util.concurrent.atomic.AtomicInteger;

/**
 * A loader thread publishes exchange rates with a volatile flag. A request thread waits for the flag,
 * then reads the rates from a plain field. The loader writes in one of two orders:
 * the data and then the flag, or the flag and then the data.
 * Count the trials where the request thread reads no rates (null).
 */
public class PiggybackDemo {
    static final class Board {
        String rates;             // a plain field
        volatile boolean ready;   // the link between the two threads
    }

    static final int TRIALS = 200_000;

    public static void main(String[] args) throws InterruptedException {
        for (int run = 1; run <= 3; run++) {
            System.out.printf("run %d: the reader got null in %,d trials with the data first, %,7d with the flag first (of %,d)%n",
                    run, nulls(true), nulls(false), TRIALS);
        }
    }

    static int nulls(boolean dataFirst) throws InterruptedException {
        Board[] boards = new Board[TRIALS];
        for (int i = 0; i < TRIALS; i++) boards[i] = new Board();
        String[] seen = new String[TRIALS];
        AtomicInteger readerAt = new AtomicInteger(-1);   // the trial that the reader waits on

        Thread loader = new Thread(() -> {
            for (int i = 0; i < TRIALS; i++) {
                while (readerAt.get() < i) Thread.onSpinWait();   // wait until the reader is at this board
                Board b = boards[i];
                if (dataFirst) {
                    b.rates = "EURUSD 1.0842";   // 1. write the data
                    b.ready = true;              // 2. then the volatile write: it carries step 1
                } else {
                    b.ready = true;              // 1. the volatile write
                    b.rates = "EURUSD 1.0842";   // 2. the data comes after it: no link covers this write
                }
            }
        });
        Thread reader = new Thread(() -> {
            for (int i = 0; i < TRIALS; i++) {
                Board b = boards[i];
                readerAt.set(i);
                while (!b.ready) Thread.onSpinWait();   // a volatile read: the loop ends when it sees true
                seen[i] = b.rates;                      // a plain read after the volatile read
            }
        });
        reader.start(); loader.start();
        loader.join(); reader.join();   // after join(), main sees each write to the array

        int n = 0;
        for (String s : seen) if (s == null) n++;
        return n;
    }
}

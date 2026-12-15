package workbench.jmm.l06;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.IntConsumer;

/**
 * A writer fills a report with a plain write and then sets the flag ready. A reader reads ready and then total.
 * The test runs once for each access mode of the flag. It counts the trials in which the reader saw
 * ready = 1 and total = 0: the flag before the data.
 */
public class ReadyFlagDemo {
    static final class Report { int total; int ready; }

    static final VarHandle READY;
    static {
        try {
            READY = MethodHandles.lookup().findVarHandle(Report.class, "ready", int.class);
        } catch (ReflectiveOperationException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    static final int TRIALS = 1 << 20;
    static final int BATCH = 32;

    public static void main(String[] args) throws InterruptedException {
        for (int run = 1; run <= 3; run++) {
            System.out.printf("run %d: flag before data with plain %,6d | opaque %,6d | release/acquire %,d | volatile %,d  (of %,d)%n",
                    run, plain(), opaque(), releaseAcquire(), volatileMode(), TRIALS);
        }
    }

    static int plain() throws InterruptedException {
        Report[] s = reports(); int[] r1 = new int[TRIALS], r2 = new int[TRIALS];
        race(i -> { s[i].total = 42; s[i].ready = 1; },
             i -> { r1[i] = s[i].ready; r2[i] = s[i].total; });
        return flagBeforeData(r1, r2);
    }

    static int opaque() throws InterruptedException {
        Report[] s = reports(); int[] r1 = new int[TRIALS], r2 = new int[TRIALS];
        race(i -> { s[i].total = 42; READY.setOpaque(s[i], 1); },
             i -> { r1[i] = (int) READY.getOpaque(s[i]); r2[i] = s[i].total; });
        return flagBeforeData(r1, r2);
    }

    static int releaseAcquire() throws InterruptedException {
        Report[] s = reports(); int[] r1 = new int[TRIALS], r2 = new int[TRIALS];
        race(i -> { s[i].total = 42; READY.setRelease(s[i], 1); },                 // the release carries total
             i -> { r1[i] = (int) READY.getAcquire(s[i]); r2[i] = s[i].total; });  // the acquire receives it
        return flagBeforeData(r1, r2);
    }

    static int volatileMode() throws InterruptedException {
        Report[] s = reports(); int[] r1 = new int[TRIALS], r2 = new int[TRIALS];
        race(i -> { s[i].total = 42; READY.setVolatile(s[i], 1); },
             i -> { r1[i] = (int) READY.getVolatile(s[i]); r2[i] = s[i].total; });
        return flagBeforeData(r1, r2);
    }

    static Report[] reports() {
        Report[] s = new Report[TRIALS];
        for (int i = 0; i < TRIALS; i++) s[i] = new Report();
        return s;
    }

    // Runs a(i) and b(i) for each trial on two threads. A small spin barrier each BATCH trials
    // keeps the two threads on the same trial at about the same time.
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
            while (other.get() < batch) Thread.onSpinWait();   // wait for the other thread
            for (int i = batch * BATCH; i < (batch + 1) * BATCH; i++) side.accept(i);
        }
    }

    static int flagBeforeData(int[] ready, int[] total) {
        int n = 0;
        for (int i = 0; i < ready.length; i++) if (ready[i] == 1 && total[i] == 0) n++;
        return n;
    }
}

package workbench.concurrency.l13;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * A test checks that a background worker recorded a refund. One version sleeps 3 ms and then looks;
 * the other version waits on a latch. Each version runs 100 times while one busy thread for each core
 * keeps the computer busy, as on a build server. -Pargs=10 changes the sleep to 10 ms.
 */
public class SleepVsLatch {
    static volatile boolean burn = true;

    // the code under test: records the refund on a second thread, about 2 ms of work
    static Thread recordAsync(Runnable whenDone) {
        Thread t = new Thread(() -> {
            long end = System.nanoTime() + 2_000_000;
            while (System.nanoTime() < end) Thread.onSpinWait();
            whenDone.run();
        });
        t.start();
        return t;
    }

    public static void main(String[] args) throws InterruptedException {
        int sleepMs = args.length > 0 ? Integer.parseInt(args[0]) : 3;
        int cores = Runtime.getRuntime().availableProcessors();
        for (int i = 0; i < cores; i++) {
            Thread b = new Thread(() -> { while (burn) Thread.onSpinWait(); });   // a busy computer
            b.setDaemon(true);
            b.start();
        }
        int sleepFailed = 0, latchFailed = 0;
        long t0 = System.nanoTime();
        for (int run = 0; run < 100; run++) {
            boolean[] recorded = {false};
            Thread t = recordAsync(() -> recorded[0] = true);
            Thread.sleep(sleepMs);                              // a guess
            if (!recorded[0]) sleepFailed++;                    // the test looks too early
            t.join();
        }
        long t1 = System.nanoTime();
        for (int run = 0; run < 100; run++) {
            CountDownLatch recorded = new CountDownLatch(1);
            recordAsync(recorded::countDown);
            if (!recorded.await(5, TimeUnit.SECONDS)) latchFailed++;   // waits for the event, 5 s at most
        }
        long t2 = System.nanoTime();
        burn = false;
        System.out.println("busy threads: " + cores);
        System.out.printf("sleep(%d ms), then assert: failed %d of 100, in %,d ms%n", sleepMs, sleepFailed, (t1 - t0) / 1_000_000);
        System.out.printf("latch.await(5 s):         failed %d of 100, in %,d ms%n", latchFailed, (t2 - t1) / 1_000_000);
    }
}

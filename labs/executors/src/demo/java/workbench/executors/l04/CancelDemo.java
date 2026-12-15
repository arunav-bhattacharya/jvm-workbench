package workbench.executors.l04;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** cancel(true) on three tasks: one that sleeps, one that reads the flag, one that never reads it. */
public class CancelDemo {
    static volatile long sink;          // keeps each result, so the JIT cannot skip the work
    static volatile long cancelledAt;   // the time of the cancel, for the report of each task

    // one slice of CPU work: 400 slices take about 0.7 seconds on the test Mac
    static long slice(long x) {
        for (int i = 0; i < 2_000_000; i++) x = x * 31 + i;
        return x;
    }

    static long sinceCancel() {
        return (System.nanoTime() - cancelledAt) / 1_000_000;
    }

    public static void main(String[] args) throws Exception {
        try (ExecutorService pool = Executors.newFixedThreadPool(3)) {
            Future<?> sleeper = pool.submit(() -> {
                try {
                    Thread.sleep(5_000);
                    System.out.println("sleeper: woke up after 5 seconds");
                } catch (InterruptedException e) {
                    System.out.println("sleeper: InterruptedException, stopped " + sinceCancel() + " ms after the cancel");
                }
            });
            Future<?> checker = pool.submit(() -> {
                long x = 0;
                for (int s = 0; s < 400; s++) {
                    if (Thread.currentThread().isInterrupted()) {
                        System.out.println("checker: saw the flag after " + s + " slices, stopped " + sinceCancel() + " ms after the cancel");
                        return;
                    }
                    x = slice(x);
                }
                sink = x;
                System.out.println("checker: ended all 400 slices");
            });
            Future<?> ignorer = pool.submit(() -> {
                long x = 0;
                for (int s = 0; s < 400; s++) x = slice(x);   // never reads the flag
                sink = x;
                System.out.println("ignorer: ended all 400 slices, " + sinceCancel() + " ms after the cancel");
            });

            Thread.sleep(100);
            cancelledAt = System.nanoTime();
            for (Future<?> f : new Future<?>[] {sleeper, checker, ignorer}) f.cancel(true);
            System.out.printf("main:    after cancel(true): isCancelled=%b/%b/%b isDone=%b/%b/%b%n",
                    sleeper.isCancelled(), checker.isCancelled(), ignorer.isCancelled(),
                    sleeper.isDone(), checker.isDone(), ignorer.isDone());
        }   // close() waits: the ignorer still computes
        System.out.println("main:    pool closed " + sinceCancel() + " ms after the cancel");
    }
}

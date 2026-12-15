package workbench.executors.l04;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** A poller that swallows InterruptedException does not stop on shutdownNow(). Pass "fix" to set the flag again. */
public class LostStopDemo {
    public static void main(String[] args) throws Exception {
        boolean fix = args.length > 0 && args[0].equals("fix");
        AtomicInteger polls = new AtomicInteger();
        // a daemon thread, so that the JVM can end while the poller still runs
        ExecutorService pool = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r, "poller");
            t.setDaemon(true);
            return t;
        });
        pool.execute(() -> {
            while (!Thread.currentThread().isInterrupted()) {
                polls.incrementAndGet();                           // ask the bank for new lines
                try {
                    Thread.sleep(50);
                } catch (InterruptedException e) {
                    System.out.println("poller: caught InterruptedException, flag is " + Thread.currentThread().isInterrupted());
                    if (fix) Thread.currentThread().interrupt();   // set the flag again
                }
            }
            System.out.println("poller: the loop read the flag, and stopped");
        });

        Thread.sleep(220);
        int before = polls.get();
        System.out.println("main:   shutdownNow() after " + before + " polls");
        long t0 = System.nanoTime();
        pool.shutdownNow();
        boolean ended = pool.awaitTermination(1, TimeUnit.SECONDS);
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.println("main:   awaitTermination(1 s) returned " + ended + " after " + ms + " ms, with "
                + (polls.get() - before) + " polls after the stop request");
    }
}

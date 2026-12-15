package workbench.vthreads.l05;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * One task waits, and its finally block needs 150 ms for cleanup. The demo cancels the task in two
 * ways, and then calls close() on the executor. Does close() wait until the cleanup is done?
 * The answer depends on the JDK.
 */
public class CloseWaitsDemo {
    public static void main(String[] args) throws Exception {
        System.out.println("JDK " + Runtime.version());
        run("future.cancel(true)");
        run("shutdownNow()");
    }

    static void run(String how) throws Exception {
        AtomicBoolean cleanupDone = new AtomicBoolean();
        CountDownLatch started = new CountDownLatch(1);
        ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor();
        Future<?> bank = perTask.submit(() -> {
            started.countDown();
            try {
                Thread.sleep(60_000);                    // the bank call: waits until an interrupt
            } catch (InterruptedException e) {
                // cancelled
            } finally {
                cleanup(150);                            // for example: give a connection back
                cleanupDone.set(true);
            }
        });
        started.await();

        long t0 = System.nanoTime();
        if (how.startsWith("future")) bank.cancel(true); // interrupts the thread, and the future is done at once
        else perTask.shutdownNow();                      // interrupts the thread, and leaves the future
        perTask.close();                                 // waits for the tasks of the executor
        System.out.printf("%-20s close() returned after %3d ms, cleanup done: %s%n",
                how, (System.nanoTime() - t0) / 1_000_000, cleanupDone.get());
        Thread.sleep(300);                               // let a cleanup that still runs end
    }

    /** Work of about {@code ms} milliseconds that an interrupt does not stop. */
    static void cleanup(long ms) {
        long end = System.nanoTime() + ms * 1_000_000;
        while (System.nanoTime() < end) {
            try {
                Thread.sleep(10);
            } catch (InterruptedException e) {
                // go on with the cleanup
            }
        }
    }
}

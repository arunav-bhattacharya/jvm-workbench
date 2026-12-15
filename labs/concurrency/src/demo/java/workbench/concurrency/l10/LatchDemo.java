package workbench.concurrency.l10;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * A shop loads three lists on three threads, and opens its doors when all three lists are in.
 *   no argument:    the door thread waits at a CountDownLatch of 3
 *   -Pargs=sleep:   the door thread sleeps 250 ms, and then it opens the doors
 */
public class LatchDemo {
    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "latch";
        String[] lists = {"price list", "stock counts", "today's offers"};
        long[] loadMs = {200, 400, 300};
        CountDownLatch loaded = new CountDownLatch(lists.length);
        long t0 = System.nanoTime();

        for (int i = 0; i < lists.length; i++) {
            String name = lists[i];
            long ms = loadMs[i];
            Thread t = new Thread(() -> {
                try {
                    Thread.sleep(ms);                                  // the load
                    System.out.printf("%5d ms  %s loaded%n", (System.nanoTime() - t0) / 1_000_000, name);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                } finally {
                    loaded.countDown();                                // one event: this list is in
                }
            }, "load-" + i);
            t.setDaemon(true);
            t.start();
        }

        if (mode.equals("sleep")) {                                    // a guess: "250 ms is enough"
            Thread.sleep(250);
            System.out.printf("%5d ms  doors open after a sleep of 250 ms, lists not loaded: %d%n",
                    (System.nanoTime() - t0) / 1_000_000, loaded.getCount());
            return;
        }

        boolean ready = loaded.await(2, TimeUnit.SECONDS);             // wait for three events, 2 s at most
        System.out.printf("%5d ms  doors open, ready=%s, lists not loaded: %d%n",
                (System.nanoTime() - t0) / 1_000_000, ready, loaded.getCount());

        // the latch stays open: one more countDown() changes nothing, and await() returns at once
        loaded.countDown();
        long t1 = System.nanoTime();
        loaded.await();
        System.out.printf("after one more countDown(): count=%d, a second await() took %d ms%n",
                loaded.getCount(), (System.nanoTime() - t1) / 1_000_000);
    }
}

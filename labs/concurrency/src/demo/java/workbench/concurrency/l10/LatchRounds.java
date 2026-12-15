package workbench.concurrency.l10;

import java.util.concurrent.CountDownLatch;

/**
 * Three till threads add up three days, with ONE CountDownLatch of 3 for all three days.
 * The latch opens on day 1 and stays open, so till-0 closes day 2 and day 3 before the other tills are done.
 */
public class LatchRounds {
    public static void main(String[] args) throws InterruptedException {
        long[] sales = new long[3];                                    // one slot for each till
        long[] workMs = {20, 150, 200};                                // till-0 is the fastest
        CountDownLatch endOfDay = new CountDownLatch(3);
        long t0 = System.nanoTime();

        Thread[] tills = new Thread[3];
        for (int w = 0; w < 3; w++) {
            int me = w;
            tills[w] = new Thread(() -> {
                try {
                    for (int d = 1; d <= 3; d++) {
                        Thread.sleep(workMs[me]);                      // add up the till
                        sales[me] = 1_000L * d * (me + 1);
                        endOfDay.countDown();
                        endOfDay.await();                              // from day 2 on, this returns at once
                        if (me == 0) {
                            System.out.printf("%5d ms  day %d closed by till-0: sales %,d (correct: %,d)%n",
                                    (System.nanoTime() - t0) / 1_000_000, d, sales[0] + sales[1] + sales[2], 6_000L * d);
                        }
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "till-" + w);
            tills[w].start();
        }
        for (Thread t : tills) t.join();
    }
}

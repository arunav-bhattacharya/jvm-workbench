package workbench.concurrency.l10;

import java.util.concurrent.BrokenBarrierException;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/**
 * Three till threads add up three days, and meet at one CyclicBarrier at the end of each day.
 * On day 4, till-2 does not come, and the other two tills wait 300 ms at most. Then main tries the broken barrier.
 */
public class BarrierDemo {
    static final long T0 = System.nanoTime();
    static long ms() { return (System.nanoTime() - T0) / 1_000_000; }

    public static void main(String[] args) throws InterruptedException {
        long[] sales = new long[3];                                    // one slot for each till
        long[] workMs = {20, 150, 200};                                // till-2 is the slowest
        int[] day = {0};
        CyclicBarrier endOfDay = new CyclicBarrier(3, () ->            // the barrier action: one time for each day
                System.out.printf("%5d ms  day %d closed by %s: sales %,d%n",
                        ms(), ++day[0], Thread.currentThread().getName(), sales[0] + sales[1] + sales[2]));

        Thread[] tills = new Thread[3];
        for (int w = 0; w < 3; w++) {
            int me = w;
            tills[w] = new Thread(() -> {
                String name = Thread.currentThread().getName();
                try {
                    for (int d = 1; d <= 3; d++) {
                        Thread.sleep(workMs[me]);                      // add up the till
                        sales[me] = 1_000L * d * (me + 1);
                        endOfDay.await();                              // wait for the other two tills
                    }
                    if (me == 2) return;                               // day 4: till-2 does not come
                    endOfDay.await(300, TimeUnit.MILLISECONDS);
                } catch (TimeoutException e) {
                    System.out.printf("%5d ms  %s: TimeoutException%n", ms(), name);
                } catch (BrokenBarrierException e) {
                    System.out.printf("%5d ms  %s: BrokenBarrierException%n", ms(), name);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "till-" + w);
            tills[w].start();
        }
        for (Thread t : tills) t.join();
        System.out.println("isBroken: " + endOfDay.isBroken());
        try {
            endOfDay.await();                                          // a broken barrier does not wait
        } catch (BrokenBarrierException e) {
            System.out.println("a later await(): BrokenBarrierException");
        }
        endOfDay.reset();
        System.out.println("after reset(), isBroken: " + endOfDay.isBroken());
    }
}

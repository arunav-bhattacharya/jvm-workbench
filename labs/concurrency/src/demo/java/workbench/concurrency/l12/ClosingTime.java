package workbench.concurrency.l12;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Three ways to stop three cooks after the last waiter ended. Two waiters put 100 orders each on a rail
 * with room for 50 tickets, and a cook needs 2 ms for one order. Each line gives the orders that were cooked,
 * the tickets that stayed on the rail, and the time from the end of the last waiter to the end of the last cook.
 */
public class ClosingTime {
    @SuppressWarnings("StringOperationCanBeSimplified")
    static final String PILL = new String("PILL");
    static volatile boolean closed;

    public static void main(String[] args) throws InterruptedException {
        run("interrupt the cooks   ");
        run("poll(1 s) and a flag  ");
        run("one pill for each cook");
    }

    static void run(String mode) throws InterruptedException {
        closed = false;
        BlockingQueue<String> rail = new ArrayBlockingQueue<>(50);
        AtomicInteger cooked = new AtomicInteger();
        boolean poll = mode.startsWith("poll");
        List<Thread> cooks = new ArrayList<>();
        for (int c = 0; c < 3; c++) {
            Thread t = new Thread(() -> {
                try {
                    while (true) {
                        String ticket = poll ? rail.poll(1, TimeUnit.SECONDS) : rail.take();
                        if (ticket == null) {                  // poll: no ticket came for 1 second
                            if (closed) break;
                            continue;
                        }
                        if (ticket == PILL) break;
                        Thread.sleep(2);                       // cook the order
                        cooked.incrementAndGet();
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();        // interrupt: stop now
                }
            });
            t.start();
            cooks.add(t);
        }
        List<Thread> waiters = new ArrayList<>();
        for (int w = 0; w < 2; w++) {
            int me = w;
            Thread t = new Thread(() -> {
                try {
                    for (int i = 0; i < 100; i++) rail.put("order-" + me + "-" + i);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            });
            t.start();
            waiters.add(t);
        }
        for (Thread t : waiters) t.join();                     // the last order is on the rail
        long t0 = System.nanoTime();
        if (mode.startsWith("interrupt")) for (Thread t : cooks) t.interrupt();
        else if (poll) closed = true;
        else for (Thread t : cooks) rail.put(PILL);
        for (Thread t : cooks) t.join();
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.printf("%s: %d of 200 orders cooked, %d tickets left on the rail, cooks ended after %,d ms%n",
                mode, cooked.get(), rail.size(), ms);
    }
}

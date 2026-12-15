package workbench.concurrency.l09;

import java.util.concurrent.ConcurrentHashMap;

/**
 * One thread runs a compute() on account acct-1 that takes 120 ms. While it runs, four other threads
 * use the map. Which of them wait?
 */
public class SlowCompute {
    static final ConcurrentHashMap<String, Integer> balances = new ConcurrentHashMap<>();
    static final Object printLock = new Object();

    public static void main(String[] args) throws InterruptedException {
        String sameBin = keyInTheBinOf("acct-1");            // a second account that the map keeps in the same bin
        for (String k : new String[] {"acct-1", "acct-2", sameBin}) balances.put(k, 500);

        Thread slow = new Thread(() -> balances.compute("acct-1", (k, v) -> {
            pause(120);                                       // slow work in the function: the bin stays locked
            return v + 20;
        }));
        slow.start();
        Thread.sleep(20);                                     // the compute is in its function now

        Thread[] others = {
            timed("get(acct-1), a read", () -> balances.get("acct-1")),
            timed("merge on acct-2, a different bin", () -> balances.merge("acct-2", 30, Integer::sum)),
            timed("merge on " + sameBin + ", the same bin", () -> balances.merge(sameBin, 30, Integer::sum)),
            timed("merge on acct-1, the same key", () -> balances.merge("acct-1", 30, Integer::sum)),
        };
        for (Thread t : others) t.join();
        slow.join();
        System.out.println("acct-1 at the end: " + balances.get("acct-1"));
    }

    interface Call { Integer run(); }

    static Thread timed(String what, Call call) {
        Thread t = new Thread(() -> {
            long t0 = System.nanoTime();
            Integer result = call.run();
            long ms = (System.nanoTime() - t0) / 1_000_000;
            synchronized (printLock) {
                System.out.printf("%-36s returned %d after %3d ms%n", what, result, ms);
            }
        });
        t.start();
        return t;
    }

    /** The bin of a key in a table of 16 bins, with the formula of the JDK 25 source of ConcurrentHashMap. */
    static int bin(String key) {
        int h = key.hashCode();
        return (h ^ (h >>> 16)) & 15;
    }

    static String keyInTheBinOf(String key) {
        for (int i = 3; ; i++) {
            if (bin("acct-" + i) == bin(key)) return "acct-" + i;
        }
    }

    static void pause(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}

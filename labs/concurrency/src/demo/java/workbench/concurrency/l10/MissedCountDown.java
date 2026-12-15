package workbench.concurrency.l10;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * Three loaders and a latch of 3. The load of the stock counts fails with an exception after 400 ms.
 *   no argument:      countDown() is the line after the load, so the failed loader does not count down
 *   -Pargs=finally:   countDown() is in a finally block, so each loader counts down
 */
public class MissedCountDown {
    static void load(String name, long ms) throws InterruptedException {
        Thread.sleep(ms);                                              // the load
        if (name.equals("stock counts")) throw new IllegalStateException("stock file not found");
    }

    public static void main(String[] args) throws InterruptedException {
        boolean inFinally = args.length > 0 && args[0].equals("finally");
        String[] lists = {"price list", "stock counts", "today's offers"};
        long[] loadMs = {200, 400, 300};
        CountDownLatch loaded = new CountDownLatch(lists.length);
        List<String> failed = new CopyOnWriteArrayList<>();
        long t0 = System.nanoTime();

        for (int i = 0; i < lists.length; i++) {
            String name = lists[i];
            long ms = loadMs[i];
            Thread t = new Thread(() -> {
                try {
                    if (inFinally) {
                        try {
                            load(name, ms);
                        } finally {
                            loaded.countDown();                        // runs after a failure too
                        }
                    } else {
                        load(name, ms);
                        loaded.countDown();                            // a failed load does not get here
                    }
                } catch (Exception e) {
                    failed.add(name);                                  // keep the failure for the door thread
                }
            }, "load-" + i);
            t.setDaemon(true);
            t.start();
        }

        boolean ready = loaded.await(2, TimeUnit.SECONDS);             // 2 s at most
        System.out.printf("%5d ms  await returned %s, count=%d, failed=%s%n",
                (System.nanoTime() - t0) / 1_000_000, ready, loaded.getCount(), failed);
    }
}

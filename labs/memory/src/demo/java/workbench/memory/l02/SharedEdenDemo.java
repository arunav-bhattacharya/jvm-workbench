package workbench.memory.l02;

import workbench.memory.Jvm;

import java.util.List;
import java.util.concurrent.CountDownLatch;

/**
 * Eight threads make 5,000,000 small arrays each, two times: with TLABs (the default), and with -XX:-UseTLAB,
 * where each new object takes its memory directly from the eden that all threads share.
 */
public class SharedEdenDemo {
    static final int THREADS = 8;
    static final int ARRAYS = 5_000_000;
    static final Object[][] LAST = new Object[THREADS][];            // the arrays escape into this field

    static long millis() throws InterruptedException {
        CountDownLatch go = new CountDownLatch(1);
        Thread[] threads = new Thread[THREADS];
        for (int t = 0; t < THREADS; t++) {
            int id = t;
            LAST[id] = new Object[64];
            threads[t] = Thread.ofPlatform().start(() -> {
                Object[] last = LAST[id];
                try { go.await(); } catch (InterruptedException e) { return; }
                for (int i = 0; i < ARRAYS; i++) last[i & 63] = new byte[24];    // 40 bytes each
            });
        }
        long start = System.nanoTime();
        go.countDown();
        for (Thread t : threads) t.join();
        return (System.nanoTime() - start) / 1_000_000;
    }

    public static void main(String[] args) throws InterruptedException {
        if (args.length == 0) {
            Jvm.run(List.of("-Xmx1g", "-Xms1g", "-XX:+UseG1GC"), SharedEdenDemo.class.getName(), "with TLABs");
            Jvm.run(List.of("-Xmx1g", "-Xms1g", "-XX:+UseG1GC", "-XX:-UseTLAB"), SharedEdenDemo.class.getName(), "with -XX:-UseTLAB");
            return;
        }
        for (int round = 1; round <= 3; round++) {
            System.out.printf("%-20s round %d: %,6d ms for 40,000,000 arrays%n", args[0], round, millis());
        }
    }
}

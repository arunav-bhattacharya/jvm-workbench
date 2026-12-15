package workbench.functional.l02.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicLong;

/** Java twin of CapturedRaceFixed.kt: two fixes for the shared box. */
public class CapturedRaceFixedJava {

    /** Fix 1: share an object that is safe for many threads. */
    static long sharedAtomic(ExecutorService pool) throws Exception {
        AtomicLong total = new AtomicLong();
        List<Future<?>> tasks = new ArrayList<>();
        for (int t = 0; t < 4; t++) {
            tasks.add(pool.submit(() -> { for (int i = 0; i < 250_000; i++) total.incrementAndGet(); }));
        }
        for (Future<?> f : tasks) f.get();
        return total.get();
    }

    /** Fix 2: share nothing. Each task counts its own work, and one thread adds the four results. */
    static long ownCounts(ExecutorService pool) throws Exception {
        List<Future<Long>> tasks = new ArrayList<>();
        for (int t = 0; t < 4; t++) {
            tasks.add(pool.submit(() -> {
                long mine = 0;                             // only this task uses it
                for (int i = 0; i < 250_000; i++) mine += 1;
                return mine;
            }));
        }
        long total = 0;
        for (Future<Long> f : tasks) total += f.get();
        return total;
    }

    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(4);
        TreeSet<Long> atomic = new TreeSet<>();
        TreeSet<Long> own = new TreeSet<>();
        for (int run = 0; run < 10; run++) {
            atomic.add(sharedAtomic(pool));
            own.add(ownCounts(pool));
        }
        System.out.println("shared AtomicLong, 10 runs: " + atomic);
        System.out.println("own counts, 10 runs:        " + own);
        pool.shutdown();
    }
}

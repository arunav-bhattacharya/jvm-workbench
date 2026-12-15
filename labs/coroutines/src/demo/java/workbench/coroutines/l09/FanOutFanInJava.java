// Java equivalent of FanOutFanIn.kt: a fixed pool takes tasks from its queue (fan-out), and an
// ExecutorCompletionService hands back results in the order they finish (fan-in). With the argument
// "async", each dish gets its own virtual thread, so all 20 start at once.
package workbench.coroutines.l09;

import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ExecutorCompletionService;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicInteger;

public class FanOutFanInJava {
    static final AtomicInteger busy = new AtomicInteger(), peak = new AtomicInteger();

    /** One dish: 50 to 150 ms of work. The two counters give the largest number of dishes in progress. */
    static String serve(String dish) throws InterruptedException {
        peak.accumulateAndGet(busy.incrementAndGet(), Math::max);
        Thread.sleep(ThreadLocalRandom.current().nextLong(50, 150)); // carrying it, serving it
        busy.decrementAndGet();
        return dish;
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length > 0 ? args[0] : "4";
        boolean team = !mode.equals("async");
        long t0 = System.nanoTime();
        try (ExecutorService pool = team ? Executors.newFixedThreadPool(Integer.parseInt(mode)) : Executors.newVirtualThreadPerTaskExecutor()) {
            ExecutorCompletionService<String> table = new ExecutorCompletionService<>(pool);
            for (int i = 1; i <= 20; i++) {
                String dish = "dish-" + i;
                table.submit(() -> serve(dish) + " by " + Thread.currentThread().getName());
            }
            Map<String, Integer> perHelper = new TreeMap<>();
            for (int i = 0; i < 20; i++) {
                String served = table.take().get();
                if (team) perHelper.merge(served.split(" by ")[1], 1, Integer::sum);
            }
            System.out.println(team ? mode + " helpers: " + perHelper : "a virtual thread for each dish: no team");
        }
        System.out.println("20 dishes took " + (System.nanoTime() - t0) / 1_000_000 + " ms, at most " + peak.get() + " at the same time");
    }
}

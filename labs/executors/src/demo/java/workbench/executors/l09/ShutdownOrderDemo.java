package workbench.executors.l09;

import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * A kitchen pool cooks dishes of 200 ms and gives each dish to a billing pool. Then the program stops.
 * Args: [right|wrong|limit]. right: the kitchen first. wrong: the billing first. limit: 8 dishes and a limit of 500 ms.
 */
public class ShutdownOrderDemo {
    static final long T0 = System.nanoTime();

    static void log(String line) {
        System.out.printf("%5d ms  %s%n", (System.nanoTime() - T0) / 1_000_000, line);
    }

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "right";
        int dishes = mode.equals("limit") ? 8 : 6;
        long limitMs = mode.equals("limit") ? 500 : 2_000;
        AtomicInteger cooked = new AtomicInteger(), billed = new AtomicInteger();
        AtomicInteger notBilled = new AtomicInteger(), interrupted = new AtomicInteger();
        ExecutorService kitchen = Executors.newFixedThreadPool(2, Thread.ofPlatform().name("kitchen-", 0).factory());
        ExecutorService billing = Executors.newFixedThreadPool(1, Thread.ofPlatform().name("billing-", 0).factory());

        for (int i = 0; i < dishes; i++) {                                // the intake: it ends before the stop
            kitchen.execute(() -> {
                try {
                    Thread.sleep(200);                                    // cook the dish
                } catch (InterruptedException e) {
                    interrupted.incrementAndGet();                        // shutdownNow() came: the dish is not done
                    return;
                }
                cooked.incrementAndGet();
                try {
                    billing.execute(billed::incrementAndGet);             // put the dish on the bill
                } catch (RejectedExecutionException e) {
                    notBilled.incrementAndGet();                          // the billing pool is closed
                }
            });
        }

        log("stop: " + dishes + " dishes in the kitchen, one limit of " + limitMs + " ms for the two pools");
        long deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(limitMs);
        List<String> order = mode.equals("wrong") ? List.of("billing", "kitchen") : List.of("kitchen", "billing");
        for (String name : order) {
            ExecutorService pool = name.equals("kitchen") ? kitchen : billing;
            pool.shutdown();                                              // no new task; the tasks in the queue still run
            long left = Math.max(0, deadline - System.nanoTime());
            if (pool.awaitTermination(left, TimeUnit.NANOSECONDS)) {
                log(name + " is closed");
            } else {
                List<Runnable> neverStarted = pool.shutdownNow();         // interrupt the tasks that run
                log(name + ": the time is over, shutdownNow() returned " + neverStarted.size() + " tasks that never started");
            }
        }
        kitchen.awaitTermination(1, TimeUnit.SECONDS);                    // the interrupted tasks end
        billing.awaitTermination(1, TimeUnit.SECONDS);
        log("cooked " + cooked + ", billed " + billed + ", cooked and not billed " + notBilled + ", interrupted " + interrupted);
    }
}

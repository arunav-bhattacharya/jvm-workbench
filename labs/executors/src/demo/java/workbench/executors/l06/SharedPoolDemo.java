package workbench.executors.l06;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ForkJoinPool;

/**
 * Slow calls with no pool fill the common pool, and a small task of another part of the program waits.
 * Pass "io" to give the slow calls their own pool.
 */
public class SharedPoolDemo {
    static String slowCall() {
        sleep(300);                                        // a call to another service
        return Thread.currentThread().getName();
    }

    public static void main(String[] args) {
        boolean ownPool = args.length > 0 && args[0].equals("io");
        int n = ForkJoinPool.getCommonPoolParallelism();
        try (ExecutorService io = Executors.newFixedThreadPool(n, Thread.ofPlatform().name("io-", 1).factory())) {
            List<CompletableFuture<String>> slow = new ArrayList<>();
            for (int i = 0; i < n; i++) {
                slow.add(ownPool
                        ? CompletableFuture.supplyAsync(SharedPoolDemo::slowCall, io)
                        : CompletableFuture.supplyAsync(SharedPoolDemo::slowCall));
            }
            // another part of the program: one small task with no pool
            long asked = System.nanoTime();
            CompletableFuture<Long> small = CompletableFuture.supplyAsync(() -> (System.nanoTime() - asked) / 1_000_000);

            System.out.println("threads in the common pool: " + n);
            System.out.println(n + " slow calls of 300 ms, the first on " + slow.get(0).join());
            System.out.println("a small task with no pool waited " + small.join() + " ms for a thread");
        }
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

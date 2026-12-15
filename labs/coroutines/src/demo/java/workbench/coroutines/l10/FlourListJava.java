// Java equivalent of FlourList.kt. One thread with an async step in the middle loses additions.
// A ReentrantLock around the full addition is correct, and each thread blocks while it waits.
package workbench.coroutines.l10;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;
import java.util.stream.IntStream;

public class FlourListJava {
    /** The recipe app: it needs 20 ms to say that one scoop of flour is 100 g. */
    static long scoopInGrams() {
        try { Thread.sleep(20); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        return 100;
    }

    static void report(String label, Map<String, Long> list, long t0) {
        System.out.printf("%-36s flour = %,6d g of 10,000 in %4d ms%n", label, list.getOrDefault("flour", 0L), (System.nanoTime() - t0) / 1_000_000);
    }

    public static void main(String[] args) {
        // 1. One thread, and an async lookup between the read and the write.
        Map<String, Long> first = new HashMap<>();
        long t0 = System.nanoTime();
        ExecutorService oneThread = Executors.newSingleThreadExecutor();
        Executor later = CompletableFuture.delayedExecutor(20, TimeUnit.MILLISECONDS);
        CompletableFuture.allOf(IntStream.range(0, 100).mapToObj(i ->
            CompletableFuture.supplyAsync(() -> first.getOrDefault("flour", 0L), oneThread)
                .thenCombine(CompletableFuture.supplyAsync(() -> 100L, later), Long::sum)   // the thread is free here
                .thenAcceptAsync(after -> first.put("flour", after), oneThread)
        ).toArray(CompletableFuture[]::new)).join();
        oneThread.shutdown();
        report("one thread, lookup in the middle", first, t0);

        // 2. A lock around the full addition: 100 virtual threads, one lookup at a time.
        Map<String, Long> second = new HashMap<>();
        ReentrantLock lock = new ReentrantLock();
        t0 = System.nanoTime();
        try (ExecutorService helpers = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 100; i++) helpers.submit(() -> {
                lock.lock();
                try { second.put("flour", second.getOrDefault("flour", 0L) + scoopInGrams()); }
                finally { lock.unlock(); }
            });
        }
        report("ReentrantLock, lookup in the middle", second, t0);

        // 3. The lookup first, and the lock only around the read and the write.
        Map<String, Long> third = new HashMap<>();
        t0 = System.nanoTime();
        try (ExecutorService helpers = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 100; i++) helpers.submit(() -> {
                long more = scoopInGrams();
                lock.lock();
                try { third.put("flour", third.getOrDefault("flour", 0L) + more); }
                finally { lock.unlock(); }
            });
        }
        report("ReentrantLock, lookup first", third, t0);
    }
}

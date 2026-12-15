package workbench.concurrency.l13;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;

/**
 * Eight callers ask a cache for the price of bread at the same time. A correct cache loads the price one time.
 * Two caches, and two tests for each: a test that sleeps 100 ms, and a test that holds the first load
 * with a latch until all eight callers wait.
 */
public class LoadsOnce {
    interface PriceCache { long priceOf(String item); }

    /** The racy cache: get, then load, then put. Each caller that finds no price loads it. */
    static PriceCache getThenPut(Function<String, Long> loader) {
        Map<String, Long> prices = new ConcurrentHashMap<>();
        return item -> {
            Long price = prices.get(item);
            if (price == null) {
                price = loader.apply(item);
                prices.put(item, price);
            }
            return price;
        };
    }

    /** The correct cache: one computeIfAbsent call. */
    static PriceCache computeIfAbsent(Function<String, Long> loader) {
        Map<String, Long> prices = new ConcurrentHashMap<>();
        return item -> prices.computeIfAbsent(item, loader);
    }

    /** The usual test: start 8 callers, sleep, count the loads. */
    static int sleepTest(Function<Function<String, Long>, PriceCache> make) throws InterruptedException {
        AtomicInteger loads = new AtomicInteger();
        PriceCache cache = make.apply(item -> { loads.incrementAndGet(); return 250L; });
        List<Thread> callers = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            Thread t = new Thread(() -> cache.priceOf("bread"));
            t.start();
            callers.add(t);
        }
        Thread.sleep(100);                                     // a guess: the callers ended
        int seen = loads.get();
        for (Thread t : callers) t.join();
        return seen;
    }

    /** The held test: the loader waits on a latch until all 8 callers wait, in the loader or in front of it. */
    static int heldTest(Function<Function<String, Long>, PriceCache> make) throws InterruptedException {
        AtomicInteger loads = new AtomicInteger();
        CountDownLatch inLoader = new CountDownLatch(1), release = new CountDownLatch(1);
        PriceCache cache = make.apply(item -> {
            loads.incrementAndGet();
            inLoader.countDown();                              // 1. a caller is in the loader
            try { release.await(); }                           //    and it stays there
            catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            return 250L;
        });
        List<Thread> callers = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            Thread t = new Thread(() -> cache.priceOf("bread"));
            t.start();
            callers.add(t);
        }
        if (!inLoader.await(5, TimeUnit.SECONDS)) throw new AssertionError("no caller came to the loader");
        awaitParked(callers, 8);                               // 2. all 8 callers wait
        release.countDown();                                   // 3. let the load end
        for (Thread t : callers) t.join();
        return loads.get();                                    // 4. 1 for a correct cache
    }

    static void awaitParked(List<Thread> threads, int n) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (threads.stream().filter(t -> t.getState() == Thread.State.BLOCKED
                || t.getState() == Thread.State.WAITING).count() < n) {
            if (System.nanoTime() > deadline) throw new AssertionError("the callers did not all wait");
            Thread.sleep(5);                                   // look again, with a time limit
        }
    }

    interface CacheTest { int loads(Function<Function<String, Long>, PriceCache> make) throws InterruptedException; }

    static void report(String name, CacheTest test, Function<Function<String, Long>, PriceCache> make) throws InterruptedException {
        int passed = 0, most = 0;
        for (int run = 0; run < 20; run++) {
            int loads = test.loads(make);
            if (loads == 1) passed++;
            most = Math.max(most, loads);
        }
        System.out.printf("%s: passed %d of 20 runs, most loads in one run: %d%n", name, passed, most);
    }

    public static void main(String[] args) throws InterruptedException {
        report("get then put,    sleep test", LoadsOnce::sleepTest, LoadsOnce::getThenPut);
        report("get then put,    held test ", LoadsOnce::heldTest, LoadsOnce::getThenPut);
        report("computeIfAbsent, sleep test", LoadsOnce::sleepTest, LoadsOnce::computeIfAbsent);
        report("computeIfAbsent, held test ", LoadsOnce::heldTest, LoadsOnce::computeIfAbsent);
    }
}

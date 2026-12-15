package workbench.functional.l03.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;

/** Java twin of Memoize.kt. */
public class MemoizeJava {

    /** Returns a function with the same answers as `f`. It computes each answer one time, and keeps it. */
    static <A, R> Function<A, R> memoize(Function<A, R> f) {
        Map<A, R> cache = new ConcurrentHashMap<>();          // captured: one cache for each memoized function
        return a -> cache.computeIfAbsent(a, f);
    }

    /** The same idea with two steps: look, and then store. Two threads can do the work two times. */
    static <A, R> Function<A, R> memoizeInTwoSteps(Function<A, R> f) {
        Map<A, R> cache = new ConcurrentHashMap<>();
        return a -> {
            R saved = cache.get(a);
            if (saved == null) { saved = f.apply(a); cache.put(a, saved); }
            return saved;
        };
    }

    /** Pure and slow: a fake food table with a search time of 50 ms. */
    static final AtomicInteger TABLE_LOOKUPS = new AtomicInteger();
    static int kcalPer100g(String food) {
        TABLE_LOOKUPS.incrementAndGet();
        try { Thread.sleep(50); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        return food.equals("oats") ? 389 : 304;
    }

    /** Impure: the number of eggs changes. */
    static int fridgeEggs = 6;
    static int eggsIn(String place) { return place.equals("fridge") ? fridgeEggs : 0; }

    /** A memoized function that calls itself: the cache is busy when the second call comes. */
    static final Function<Integer, Integer> SUM_TO = memoize(n -> n == 0 ? 0 : n + sumToAgain(n - 1));
    static int sumToAgain(int n) { return SUM_TO.apply(n); }

    /** Eight threads ask for the same food at the same time. Returns the number of lookups. */
    static int lookupsWithEightThreads(Function<String, Integer> kcal) throws InterruptedException {
        TABLE_LOOKUPS.set(0);
        CountDownLatch go = new CountDownLatch(1);
        List<Thread> threads = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            threads.add(Thread.ofPlatform().start(() -> {
                try { go.await(); } catch (InterruptedException e) { return; }
                kcal.apply("oats");
            }));
        }
        go.countDown();
        for (Thread t : threads) t.join();
        return TABLE_LOOKUPS.get();
    }

    static void fiveCalls(String name, Function<String, Integer> f) {
        TABLE_LOOKUPS.set(0);
        long start = System.nanoTime();
        List<Integer> answers = List.of("oats", "honey", "oats", "oats", "honey").stream().map(f).toList();
        System.out.printf("%-9s %s, lookups: %d, %d ms%n", name, answers, TABLE_LOOKUPS.get(), (System.nanoTime() - start) / 1_000_000);
    }

    public static void main(String[] args) throws InterruptedException {
        fiveCalls("plain", MemoizeJava::kcalPer100g);
        fiveCalls("memoized", memoize(MemoizeJava::kcalPer100g));

        System.out.println("8 threads, computeIfAbsent: " + lookupsWithEightThreads(memoize(MemoizeJava::kcalPer100g)) + " lookup(s)");
        System.out.println("8 threads, look and store:  " + lookupsWithEightThreads(memoizeInTwoSteps(MemoizeJava::kcalPer100g)) + " lookup(s)");

        Function<String, Integer> eggs = memoize(MemoizeJava::eggsIn);
        System.out.println("eggs in the fridge, memoized: " + eggs.apply("fridge"));
        fridgeEggs = 2;                                       // a person makes an omelette
        System.out.println("after the omelette, memoized: " + eggs.apply("fridge") + ", correct: " + eggsIn("fridge"));

        System.out.println("sumTo(3) = " + SUM_TO.apply(3));
        try { System.out.println("sumTo(20) = " + SUM_TO.apply(20)); } catch (IllegalStateException e) { System.out.println("sumTo(20): " + e); }
    }
}

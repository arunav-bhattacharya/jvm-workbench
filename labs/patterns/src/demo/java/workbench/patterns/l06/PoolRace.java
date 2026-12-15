package workbench.patterns.l06;

import java.util.Map;
import java.util.concurrent.BrokenBarrierException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;

/** Eight threads ask for the same new product code at the same time. How many objects does the pool build? */
public class PoolRace {
    static final int CODES = 1_000, THREADS = 8;

    static final AtomicInteger built = new AtomicInteger();

    static final class Product {
        final String code;
        Product(String code) { this.code = code; built.incrementAndGet(); }
    }

    // wrong: a different thread can look between the get and the put
    static Product lookThenPut(Map<String, Product> pool, String code) {
        Product found = pool.get(code);
        if (found == null) {
            found = new Product(code);
            pool.put(code, found);
        }
        return found;
    }

    // correct: the look and the put are one step
    static Product oneStep(Map<String, Product> pool, String code) {
        return pool.computeIfAbsent(code, Product::new);
    }

    static int race(Function<Map<String, Product>, Function<String, Product>> of) throws InterruptedException {
        built.set(0);
        Function<String, Product> ask = of.apply(new ConcurrentHashMap<>());
        CyclicBarrier together = new CyclicBarrier(THREADS);      // all eight threads start each code at the same time
        Thread[] threads = new Thread[THREADS];
        for (int t = 0; t < THREADS; t++) {
            threads[t] = new Thread(() -> {
                try {
                    for (int i = 0; i < CODES; i++) {
                        together.await();
                        ask.apply("T-" + i);
                    }
                } catch (InterruptedException | BrokenBarrierException e) {
                    throw new IllegalStateException(e);
                }
            });
            threads[t].start();
        }
        for (Thread t : threads) t.join();
        return built.get();
    }

    public static void main(String[] args) throws InterruptedException {
        System.out.println(CODES + " codes, " + THREADS + " threads");
        System.out.println("get, then put:   " + race(pool -> code -> lookThenPut(pool, code)) + " objects");
        System.out.println("computeIfAbsent: " + race(pool -> code -> oneStep(pool, code)) + " objects");
    }
}

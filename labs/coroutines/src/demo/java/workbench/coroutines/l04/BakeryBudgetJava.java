// Java equivalent of BakeryBudget.kt: one pool of 64 threads for all blocking calls, or a pool of 20
// for the bakery only (a bulkhead). 100 bakery calls block for 400 ms each. 50 ms later, one call of
// the recipe book (10 ms) asks for a thread of the shared pool. Pass "view" for the pool of 20.
package workbench.coroutines.l04;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

public class BakeryBudgetJava {
    public static void main(String[] args) throws InterruptedException {
        boolean ownPool = args.length > 0 && args[0].equals("view");
        AtomicInteger active = new AtomicInteger();
        AtomicInteger peak = new AtomicInteger();
        long t0 = System.nanoTime();
        try (ExecutorService io = Executors.newFixedThreadPool(64);
             ExecutorService bakery = ownPool ? Executors.newFixedThreadPool(20) : io) {
            for (int i = 0; i < 100; i++) {
                bakery.submit(() -> {
                    peak.accumulateAndGet(active.incrementAndGet(), Math::max);
                    try { Thread.sleep(400); } catch (InterruptedException e) { return; }   // the bakery is slow
                    active.decrementAndGet();
                });
            }
            Thread.sleep(50);
            long asked = System.nanoTime();
            CompletableFuture.runAsync(() -> {
                System.out.printf("the recipe book waited %d ms for a thread of the shared pool%n", (System.nanoTime() - asked) / 1_000_000);
                try { Thread.sleep(10); } catch (InterruptedException e) { }                 // a short blocking database call
            }, io).join();
        }   // close() waits for the 100 bakery calls
        System.out.printf("bakery calls on %s: peak %d at once, all 100 done after %d ms%n",
            ownPool ? "a pool of 20" : "the shared pool of 64", peak.get(), (System.nanoTime() - t0) / 1_000_000);
    }
}

// Java equivalent of StateUpdates.kt: the same races on an AtomicReference, and the same repairs
// (updateAndGet is a compare-and-set loop; compareAndSet lets one thread win).
package workbench.coroutines.l08;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;
import java.util.function.Predicate;

public class StateUpdatesJava {
    /** 8 helpers each add 1 plate to a shared count 100,000 times. */
    static void countPlates(String label, Consumer<AtomicReference<Long>> add) {
        AtomicReference<Long> platesServed = new AtomicReference<>(0L);
        try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) pool.submit(() -> { for (int i = 0; i < 100_000; i++) add.accept(platesServed); });
        }
        System.out.printf("%-38s expected 800000, got %d%n", label, platesServed.get());
    }

    /** 8 helpers each try to serve each of 100,000 dishes. One helper can serve one dish. */
    static void serveDishes(String label, Predicate<AtomicReference<String>> serve) {
        List<AtomicReference<String>> dishes = new ArrayList<>();
        for (int i = 0; i < 100_000; i++) dishes.add(new AtomicReference<>("COOKING"));
        AtomicInteger served = new AtomicInteger();
        try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) pool.submit(() -> { for (var dish : dishes) if (serve.test(dish)) served.incrementAndGet(); });
        }
        System.out.printf("%-38s expected 100000 times true, got %d%n", label, served.get());
    }

    public static void main(String[] args) {
        countPlates("set(get() + 1)", ref -> ref.set(ref.get() + 1));                 // read, then write: loses updates
        countPlates("updateAndGet(c -> c + 1)", ref -> ref.updateAndGet(c -> c + 1)); // compare-and-set in a loop

        serveDishes("if (get() == COOKING) set(SERVED)", ref -> {                     // check, then act: two helpers can win
            if (ref.get().equals("COOKING")) { ref.set("SERVED"); return true; }
            return false;
        });
        serveDishes("compareAndSet(COOKING, SERVED)", ref -> ref.compareAndSet("COOKING", "SERVED"));   // one helper wins
    }
}

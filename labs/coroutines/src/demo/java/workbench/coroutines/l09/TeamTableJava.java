// Java equivalent of TeamTable.kt: three pool threads cook six dishes of 100 ms each. An
// ExecutorCompletionService has no close(): the caller counts, and calls take() one time for each dish.
// When one dish fails, get() throws, but the pool does not stop the other dishes: close() waits for them.
package workbench.coroutines.l09;

import java.io.IOException;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorCompletionService;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

public class TeamTableJava {
    static void dinner(boolean fails) throws InterruptedException {
        long t0 = System.nanoTime();
        AtomicInteger cooked = new AtomicInteger();
        int atTable = 0;
        String end;
        try (ExecutorService pool = Executors.newFixedThreadPool(3)) {
            ExecutorCompletionService<String> table = new ExecutorCompletionService<>(pool);
            for (int i = 1; i <= 6; i++) {
                String dish = "dish-" + i;
                table.submit(() -> {
                    Thread.sleep(100); // cooking
                    if (fails && dish.equals("dish-2")) throw new IOException("the oven broke");
                    cooked.incrementAndGet();
                    return dish;
                });
            }
            try {
                for (int i = 0; i < 6; i++) { table.take().get(); atTable++; } // the caller knows the number
                end = "the loop ended after " + (System.nanoTime() - t0) / 1_000_000 + " ms";
            } catch (ExecutionException e) {
                end = e.getCause().getClass().getSimpleName() + " after " + (System.nanoTime() - t0) / 1_000_000 + " ms: " + e.getCause().getMessage();
            }
        } // close() waits for each task that the pool accepted
        System.out.printf("%-8s %d plates at the table, %d dishes cooked when the pool closed after %d ms, %s%n",
            fails ? "fails" : "counted", atTable, cooked.get(), (System.nanoTime() - t0) / 1_000_000, end);
    }

    public static void main(String[] args) throws InterruptedException {
        dinner(false);
        dinner(true);
    }
}

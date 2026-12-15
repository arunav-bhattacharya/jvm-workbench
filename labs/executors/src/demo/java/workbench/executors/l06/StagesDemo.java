package workbench.executors.l06;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Three ways to add a step to a CompletableFuture. The form of the step tells you which method to use. */
public class StagesDemo {
    /** The receipt service: a call that is already asynchronous. It returns its own future. */
    static CompletableFuture<String> receiptFor(int amount, Executor io) {
        return CompletableFuture.supplyAsync(() -> {
            sleep(100);
            return "receipt for " + amount + " USD";
        }, io);
    }

    public static void main(String[] args) {
        try (ExecutorService io = Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory())) {
            CompletableFuture<Integer> six = CompletableFuture.completedFuture(6);

            // plain code, from a value to a value
            CompletableFuture<Integer> amount = six.thenApply(n -> n * 7);
            System.out.println("thenApply(n -> n * 7):        " + amount.join());

            // a step that returns a future, with thenApply: a future in a future
            CompletableFuture<CompletableFuture<String>> nested = amount.thenApply(n -> receiptFor(n, io));
            CompletableFuture<String> inner = nested.join();
            System.out.println("thenApply(receiptFor):        a " + inner.getClass().getSimpleName() + ", isDone=" + inner.isDone());

            // the same step with thenCompose: one future
            CompletableFuture<String> flat = amount.thenCompose(n -> receiptFor(n, io));
            System.out.println("thenCompose(receiptFor):      " + flat.join());

            // two futures, and a step that needs the two results
            CompletableFuture<Integer> price = CompletableFuture.supplyAsync(() -> { sleep(100); return 100; }, io);
            CompletableFuture<Integer> tax = CompletableFuture.supplyAsync(() -> { sleep(100); return 8; }, io);
            CompletableFuture<Integer> total = price.thenCombine(tax, Integer::sum);
            System.out.println("price.thenCombine(tax, sum):  " + total.join());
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

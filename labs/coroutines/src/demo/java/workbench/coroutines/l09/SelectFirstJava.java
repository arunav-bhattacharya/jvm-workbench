// Java equivalent of SelectFirst.kt: CompletableFuture.anyOf completes with the first future to
// finish, and completeOnTimeout supplies a fallback. cancel(true) only marks the future as cancelled:
// the call behind it runs to its end, and this demo prints the time when it ends.
package workbench.coroutines.l09;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class SelectFirstJava {
    static long t0;
    static long ms() { return (System.nanoTime() - t0) / 1_000_000; }

    /** One phone call to a bakery. It prints a line when the call ends, also after a cancel of its future. */
    static String ask(String bakery, long answerMs, String answer) {
        try { Thread.sleep(answerMs); } catch (InterruptedException e) { System.out.println("  the call to the " + bakery + " got an interrupt after " + ms() + " ms"); return null; }
        System.out.println("  the call to the " + bakery + " ran to its end, after " + ms() + " ms");
        return bakery + ": " + answer;
    }

    public static void main(String[] args) {
        long budgetMs = args.length > 0 ? Long.parseLong(args[0]) : 500;
        for (int round = 1; round <= 2; round++) { // round 1 includes the start of the JVM classes; round 2 does not
            t0 = System.nanoTime();
            try (ExecutorService phones = Executors.newVirtualThreadPerTaskExecutor()) {
                CompletableFuture<String> corner = CompletableFuture.supplyAsync(() -> ask("corner bakery", 300, "one rye loaf left"), phones);
                CompletableFuture<String> market = CompletableFuture.supplyAsync(() -> ask("market bakery", 120, "plenty of sourdough"), phones);
                Object answer = CompletableFuture.anyOf(corner, market)
                    .completeOnTimeout("nobody answered within " + budgetMs + " ms: we bake our own bread", budgetMs, TimeUnit.MILLISECONDS)
                    .join();
                corner.cancel(true); market.cancel(true); // only marks the futures; the calls run on
                System.out.printf("round %d, after %d ms: %s%n", round, ms(), answer);
                System.out.println("  corner.isCancelled() = " + corner.isCancelled());
            } // close() waits for the two calls
        }

        // Two futures that are complete: which one does anyOf take?
        CompletableFuture<String> first = CompletableFuture.completedFuture("first");
        CompletableFuture<String> second = CompletableFuture.completedFuture("second");
        int took = 0;
        for (int i = 0; i < 1_000; i++) if (CompletableFuture.anyOf(first, second).join().equals("first")) took++;
        System.out.println("two complete futures, 1000 rounds: anyOf took the first future " + took + " times");
    }
}

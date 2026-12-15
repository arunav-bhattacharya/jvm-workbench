// Java equivalent of QuietTimeout.kt: a future that fails with a timeout tells no one.
// The caller sees the TimeoutException only if it joins that future.
package workbench.coroutines.l05;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class QuietTimeoutJava {
    static long t0;
    static long ms() { return (System.nanoTime() - t0) / 1_000_000; }
    static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); } }

    public static void main(String[] args) {
        boolean asError = args.length > 0 && args[0].equals("error");
        t0 = System.nanoTime();
        try (ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
            // the bread order: the bakery needs 1 s, and we wait 100 ms
            CompletableFuture<String> bread = CompletableFuture
                .supplyAsync(() -> { sleep(1_000); return "bread"; }, pool)
                .orTimeout(100, TimeUnit.MILLISECONDS);
            CompletableFuture<Void> soup = CompletableFuture.runAsync(() -> {
                sleep(300);
                System.out.println("the soup is ready at " + ms() + " ms");
            }, pool);
            try {
                if (asError) bread.join(); // only a join shows the timeout
                soup.join();
                System.out.println("the caller got no exception at " + ms() + " ms, and the bread future failed = " + bread.isCompletedExceptionally());
            } catch (CompletionException e) {
                System.out.println("the caller got " + e.getCause().getClass().getSimpleName() + " at " + ms() + " ms");
            }
        } // close() waits for the bakery task, which no one stopped
        System.out.println("the pool closed at " + ms() + " ms");
    }
}

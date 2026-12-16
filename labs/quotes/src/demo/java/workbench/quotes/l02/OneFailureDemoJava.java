// Java equivalent: plain futures have no parent, so a failure stays in its own future
package workbench.quotes.l02;

import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

/** One request of 41 fails. What happens to the others? */
public class OneFailureDemoJava {
    static String state(CompletableFuture<String> f) {
        try {
            f.get();
            return "ok";
        } catch (ExecutionException e) {
            return "failed: " + e.getCause().getMessage();
        } catch (InterruptedException e) {
            return "interrupted";
        }
    }

    static String price() {
        try {
            Thread.sleep(200);
        } catch (InterruptedException e) {
            return null;
        }
        return "12.41";
    }

    public static void main(String[] args) {
        try (ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
            List<CompletableFuture<String>> others = IntStream.range(0, 40)          // 40 requests wait for a price
                    .mapToObj(i -> CompletableFuture.supplyAsync(OneFailureDemoJava::price, pool)).toList();
            CompletableFuture<String> failing = CompletableFuture.supplyAsync(() -> {
                throw new IllegalStateException("no quote for ATHENS");
            }, pool);
            System.out.println("futures with no parent:");
            System.out.println("  the request that failed: " + state(failing));
            System.out.println("  the 40 other requests:   "
                    + others.stream().map(OneFailureDemoJava::state).collect(Collectors.groupingBy(s -> s, Collectors.counting())));
            System.out.println("  a request after that:    " + state(CompletableFuture.supplyAsync(OneFailureDemoJava::price, pool)));
        }
    }
}

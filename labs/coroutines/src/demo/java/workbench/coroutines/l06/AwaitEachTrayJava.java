// Java equivalent of AwaitEachTray.kt: a CompletableFuture has no parent, so a failed future does
// nothing to the other futures. The failure stays in the future until join(), as an async under a
// supervisor keeps it until await().
package workbench.coroutines.l06;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class AwaitEachTrayJava {
    static class BurnedException extends RuntimeException {
        BurnedException(String message) { super(message); }
    }

    static long begin;
    static void at(String msg) { System.out.printf("%5d ms  %s%n", (System.nanoTime() - begin) / 1_000_000, msg); }
    static void bake(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { throw new IllegalStateException(e); }
    }

    public static void main(String[] args) {
        begin = System.nanoTime();
        try (ExecutorService oven = Executors.newVirtualThreadPerTaskExecutor()) {
            Map<String, CompletableFuture<Void>> trays = new LinkedHashMap<>();
            trays.put("cookies", CompletableFuture.runAsync(() -> bake(300), oven));
            trays.put("scones", CompletableFuture.runAsync(() -> { bake(50); throw new BurnedException("the scones burned"); }, oven));
            trays.put("muffins", CompletableFuture.runAsync(() -> bake(100), oven));

            Map<String, String> result = new LinkedHashMap<>();
            trays.forEach((name, tray) -> {
                try {
                    tray.join();
                    result.put(name, "baked");
                } catch (CompletionException e) {
                    at("join of the " + name + " threw CompletionException with a " + e.getCause().getClass().getSimpleName());
                    result.put(name, "failed: " + e.getCause().getMessage());
                }
            });
            at("the caller has " + result);
        }
    }
}

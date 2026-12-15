// Java equivalent of ScopeWaits.kt: close() of an executor waits for each task that the executor accepted (JDK 19 and later).
// A try-with-resources block is the closest Java match for coroutineScope. It does not cancel the other tasks when one task fails.
package workbench.coroutines.l02;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class ScopeWaitsJava {
    static final List<Map.Entry<String, Long>> GROCERS =
        List.of(Map.entry("greengrocer", 300L), Map.entry("market", 120L), Map.entry("farm-stand", 200L));

    static void ask(String grocer, long ms, boolean fail) {
        try {
            Thread.sleep(ms);   // stands in for a text message and its reply
        } catch (InterruptedException e) {
            System.out.println("  " + grocer + ": interrupted");
            return;
        }
        if (fail && grocer.equals("market")) throw new IllegalStateException("the market is closed");
        System.out.println("  " + grocer + " answered after " + ms + " ms");
    }

    /** Asks each grocer, and returns only after each task that it started ended. */
    static void callAhead(boolean fail) {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            GROCERS.forEach(g -> executor.submit(() -> ask(g.getKey(), g.getValue(), fail)));
        }   // close() waits here
    }

    /** The same tasks, but on an executor of the caller: this method returns at once. */
    static void callAheadOn(ExecutorService executor) {
        GROCERS.forEach(g -> executor.submit(() -> ask(g.getKey(), g.getValue(), false)));
    }

    /** No argument: try-with-resources. "outer": the tasks start on the executor of main. "fail": the market throws. */
    public static void main(String[] args) {
        String mode = args.length > 0 ? args[0] : "scope";
        long start = System.nanoTime();
        try (ExecutorService outer = Executors.newVirtualThreadPerTaskExecutor()) {
            if (mode.equals("outer")) callAheadOn(outer); else callAhead(mode.equals("fail"));
            System.out.printf("callAhead returned after %d ms%n", (System.nanoTime() - start) / 1_000_000);
        }
    }
}

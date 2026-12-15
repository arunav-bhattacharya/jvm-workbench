package workbench.kotlin.l01.demo;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Supplier;

/** Java twin of TimedAsyncDemo.kt. The lambda of the caller is an object, and supplyAsync gets a second one. */
public class TimedAsyncDemoJava {

    static <T> CompletableFuture<T> timedAsync(String label, Executor executor, Supplier<T> block) {
        return CompletableFuture.supplyAsync(() -> InlineDemoJava.timedJava(label, block), executor);
    }

    public static void main(String[] args) {
        ExecutorService nightShift = Executors.newSingleThreadExecutor(r -> new Thread(r, "night-shift"));
        CompletableFuture<String> done =
                timedAsync("print", nightShift, () -> "printed on " + Thread.currentThread().getName());
        System.out.println(done.join());
        nightShift.shutdown();
    }
}

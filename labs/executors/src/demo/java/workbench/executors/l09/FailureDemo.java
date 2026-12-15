package workbench.executors.l09;

import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadFactory;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/** Named threads with an UncaughtExceptionHandler. Which failures does the handler see? */
public class FailureDemo {
    public static void main(String[] args) throws Exception {
        ThreadFactory factory = Thread.ofPlatform()
                .name("grill-", 0)                                       // grill-0, grill-1, ...
                .uncaughtExceptionHandler((t, e) -> System.out.println("   handler: " + t.getName() + " died of " + e))
                .factory();
        try (ExecutorService pool = Executors.newFixedThreadPool(1, factory)) {
            System.out.println("1. execute() a task that throws");
            pool.execute(() -> { throw new IllegalStateException("the grill went out"); });
            Thread.sleep(200);
            System.out.println("   the next task runs on " + pool.submit(() -> Thread.currentThread().getName()).get());

            System.out.println("2. submit() a task that throws");
            Future<?> f = pool.submit(() -> { throw new IllegalStateException("a negative price"); });
            Thread.sleep(200);
            System.out.println("   (no line from the handler) the next task runs on " + pool.submit(() -> Thread.currentThread().getName()).get());
            System.out.println("   the Future has it: state() is " + f.state() + ", exceptionNow() is " + f.exceptionNow());
            try {
                f.get();
            } catch (ExecutionException e) {
                System.out.println("   get() throws ExecutionException, with the cause " + e.getCause());
            }
        }

        // 3. which methods of a pool go through execute()?
        AtomicInteger calls = new AtomicInteger();
        ThreadPoolExecutor counting = new ThreadPoolExecutor(1, 1, 0, TimeUnit.MILLISECONDS, new LinkedBlockingQueue<>()) {
            @Override
            public void execute(Runnable task) {
                calls.incrementAndGet();                                   // each task of the pool comes through here
                super.execute(task);
            }
        };
        try (counting) {
            System.out.println("3. calls of execute() in a pool that counts them");
            counting.submit(() -> "a").get();
            System.out.println("   after submit() of one task:      " + calls.get());
            List<Callable<String>> two = List.of(() -> "b", () -> "c");
            counting.invokeAll(two);
            System.out.println("   after invokeAll() of two tasks:  " + calls.get());
            CompletableFuture.supplyAsync(() -> "d", counting).join();
            System.out.println("   after supplyAsync(task, pool):   " + calls.get());
        }
    }
}

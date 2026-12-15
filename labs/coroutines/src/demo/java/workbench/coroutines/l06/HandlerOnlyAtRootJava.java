// Java equivalent of HandlerOnlyAtRoot.kt: execute() sends the exception of a task to the
// uncaught exception handler of the thread (as a launch at the top and its handler). submit() keeps
// the exception in the Future until get() (as an async at the top and await).
package workbench.coroutines.l06;

import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

public class HandlerOnlyAtRootJava {
    static class BurnedException extends RuntimeException {
        BurnedException(String message) { super(message); }
    }

    public static void main(String[] args) throws Exception {
        Thread.UncaughtExceptionHandler handler = (t, e) -> System.out.println("  handler got: " + e.getMessage() + " (on " + t.getName() + ")");
        // the last stop of the JVM for an exception that no code caught
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> System.out.println("  the default handler of the JVM got: " + e.getMessage()));
        ExecutorService oven = Executors.newFixedThreadPool(2, r -> {
            Thread t = new Thread(r, "oven");
            t.setUncaughtExceptionHandler(handler);
            return t;
        });
        Runnable failing = () -> { throw new BurnedException("the tray burned"); };

        System.out.println("1. execute(): the handler of the thread gets the exception");
        oven.execute(failing);
        Thread.sleep(100);

        System.out.println("2. submit() with no get():");
        Future<?> f = oven.submit(failing);
        Thread.sleep(100);
        System.out.println("  no line from the handler");
        try { f.get(); } catch (ExecutionException e) { System.out.println("  get threw: " + e.getCause().getMessage()); }

        System.out.println("3. execute() on a pool with no handler:");
        ExecutorService bare = Executors.newFixedThreadPool(2);
        bare.execute(failing);
        Thread.sleep(100);

        oven.shutdown();
        bare.shutdown();
        oven.awaitTermination(5, TimeUnit.SECONDS);
        bare.awaitTermination(5, TimeUnit.SECONDS);
    }
}

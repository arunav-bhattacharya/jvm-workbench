package workbench.executors.l09;

import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadFactory;

/**
 * Three pools of 2 threads, and one task that hangs. Which pool has the stuck thread?
 * Args: [named] gives each pool a name; [hold] keeps the JVM for 30 s, for jcmd.
 */
public class NamesDemo {
    static void waitForPrinter(CountDownLatch printer) {
        try {
            printer.await();                               // the printer never answers
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    static ExecutorService pool(String name, boolean named) {
        ThreadFactory factory = named
                ? Thread.ofPlatform().name(name + "-", 0).factory()      // grill-0, grill-1, ...
                : Executors.defaultThreadFactory();                       // pool-N-thread-M
        ExecutorService pool = Executors.newFixedThreadPool(2, factory);
        pool.execute(() -> {});
        pool.execute(() -> {});                            // two tasks, so the two threads exist
        return pool;
    }

    public static void main(String[] args) throws InterruptedException {
        boolean named = args.length > 0 && !args[0].equals("plain");
        boolean hold = args.length > 0 && args[args.length - 1].equals("hold");
        ExecutorService grill = pool("grill", named);
        ExecutorService fryer = pool("fryer", named);
        ExecutorService billing = pool("billing", named);
        CountDownLatch printer = new CountDownLatch(1);
        billing.execute(() -> waitForPrinter(printer));    // one thread of the billing pool hangs
        Thread.sleep(200);

        Map<String, String> lines = new TreeMap<>();       // what a thread dump shows: name, state, place
        Thread.getAllStackTraces().forEach((thread, stack) -> {
            for (StackTraceElement frame : stack) {
                boolean idle = frame.getMethodName().equals("getTask");
                if (idle || frame.getMethodName().equals("waitForPrinter")) {
                    lines.put(thread.getName(), String.format("%-16s %-8s %s", thread.getName(), thread.getState(),
                            idle ? "idle, waits for a task" : "in NamesDemo.waitForPrinter"));
                    break;
                }
            }
        });
        lines.values().forEach(System.out::println);

        if (hold) {
            System.out.println("for 30 s, run: jcmd " + ProcessHandle.current().pid() + " Thread.print");
            Thread.sleep(30_000);
        }
        printer.countDown();
        grill.shutdown();
        fryer.shutdown();
        billing.shutdown();
    }
}

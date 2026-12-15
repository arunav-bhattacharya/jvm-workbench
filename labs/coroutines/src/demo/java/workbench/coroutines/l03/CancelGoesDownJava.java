// Java equivalent of CancelGoesDown.kt with a virtual-thread executor (JDK 21+, no preview APIs).
// An executor is one level only: cancel(true) on one Future interrupts that task, and shutdownNow()
// interrupts all the tasks. No argument: cancel the gravy only. "course": stop the executor.
// (The "throw" mode has no twin: a Java task has no parent that reads its exception.)
package workbench.coroutines.l03;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

public class CancelGoesDownJava {
    static long t0;
    static void log(String msg) { System.out.printf("[%4d ms] %s%n", (System.nanoTime() - t0) / 1_000_000, msg); }

    static void cook(String dish) {
        try {
            Thread.sleep(300);
            log(dish + ": done");
        } catch (InterruptedException e) {
            log(dish + ": cancelled");
        }
    }

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "dish";
        t0 = System.nanoTime();
        ExecutorService course = Executors.newVirtualThreadPerTaskExecutor();
        course.submit(() -> cook("roast"));
        course.submit(() -> cook("potatoes"));
        Future<?> gravy = course.submit(() -> cook("gravy"));
        Thread.sleep(100);
        if (mode.equals("course")) {
            course.shutdownNow();                 // interrupts each task that still runs
            log("shutdownNow sent to the executor");
        } else {
            gravy.cancel(true);                   // interrupts this task only
            log("cancel sent to the gravy only");
        }
        course.shutdown();
        course.awaitTermination(5, TimeUnit.SECONDS);
        log("executor ended");
    }
}

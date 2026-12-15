// Java equivalent of HearACancel.kt: Future.cancel(true) sets the interrupt flag of the thread,
// and a thread that waits in sleep() gets an InterruptedException.
package workbench.coroutines.l05;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

public class HearACancelJava {
    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newSingleThreadExecutor();
        CountDownLatch ended = new CountDownLatch(1);
        Future<?> cook = pool.submit(() -> {
            try {
                Thread.sleep(10_000); // the soup needs 10 s
                System.out.println("cook: the soup is ready"); // not printed
            } catch (InterruptedException e) {
                System.out.println("cook: sleep threw InterruptedException");
                Thread.currentThread().interrupt(); // keep the request for the caller of this code
            } finally {
                System.out.println("cook: finally runs");
                ended.countDown();
            }
        });
        Thread.sleep(100);
        System.out.printf("before cancel(true): isCancelled = %b, isDone = %b%n", cook.isCancelled(), cook.isDone());
        cook.cancel(true); // sets the interrupt flag of the worker thread, and returns
        System.out.printf("after cancel(true):  isCancelled = %b, isDone = %b%n", cook.isCancelled(), cook.isDone());
        ended.await(); // the Future cannot wait for the task, so a latch does
        pool.shutdown();
        pool.awaitTermination(10, TimeUnit.SECONDS);
    }
}

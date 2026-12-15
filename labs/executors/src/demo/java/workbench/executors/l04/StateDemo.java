package workbench.executors.l04;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.function.Supplier;

/** state(), resultNow() and exceptionNow() on one Future in each of the four states. */
public class StateDemo {
    static String call(Supplier<Object> read) {
        try {
            return String.valueOf(read.get());
        } catch (IllegalStateException e) {
            return "throws IllegalStateException: " + e.getMessage();
        }
    }

    public static void main(String[] args) throws Exception {
        try (ExecutorService pool = Executors.newFixedThreadPool(4)) {
            CountDownLatch hold = new CountDownLatch(1);
            Future<String> running = pool.submit(() -> { hold.await(); return "LATE"; });
            Future<String> success = pool.submit(() -> "APPROVED");
            Future<String> failed = pool.submit(() -> { throw new IOException("bank is down"); });
            Future<String> cancelled = pool.submit(() -> { Thread.sleep(5_000); return "NEVER"; });
            Thread.sleep(100);
            cancelled.cancel(true);

            for (Future<String> f : List.of(running, success, failed, cancelled)) {
                System.out.println(f.state());
                System.out.println("  resultNow():    " + call(f::resultNow));
                System.out.println("  exceptionNow(): " + call(f::exceptionNow));
            }
            try {
                failed.get();
            } catch (ExecutionException e) {
                System.out.println("get() on the failed task: ExecutionException, cause: " + e.getCause());
            }
            hold.countDown();
        }
    }
}

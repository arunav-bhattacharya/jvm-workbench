package workbench.executors.l04;

import java.util.concurrent.CancellationException;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** cancel(false) and cancel(true) on a task that ended, a task in the queue, and a task that runs. */
public class CancelStateDemo {
    static void scenario(boolean mayInterrupt) throws Exception {
        boolean[] workEnded = new boolean[1];
        boolean[] queuedRan = new boolean[1];
        System.out.println("cancel(" + mayInterrupt + ")");
        try (ExecutorService pool = Executors.newFixedThreadPool(1)) {   // one thread: the third task waits in the queue
            Future<String> ended = pool.submit(() -> "APPROVED");
            ended.get();
            CountDownLatch started = new CountDownLatch(1);
            Future<String> running = pool.submit(() -> {
                started.countDown();
                Thread.sleep(300);                  // the call to the bank
                workEnded[0] = true;                // the card is charged
                return "APPROVED";
            });
            Future<?> queued = pool.submit(() -> { queuedRan[0] = true; });
            started.await();

            System.out.println("  task that ended:    returned " + ended.cancel(mayInterrupt) + ", state " + ended.state());
            System.out.println("  task in the queue:  returned " + queued.cancel(mayInterrupt) + ", state " + queued.state());
            System.out.println("  task that runs:     returned " + running.cancel(mayInterrupt) + ", state " + running.state());
            try {
                running.get();
            } catch (CancellationException e) {
                System.out.println("  get() on the task that runs: CancellationException");
            }
        }   // close() waits for the task that runs
        System.out.println("  after close(): the task that ran ended its work = " + workEnded[0]
                + ", the task in the queue ran = " + queuedRan[0]);
    }

    public static void main(String[] args) throws Exception {
        scenario(false);
        scenario(true);
    }
}

package workbench.vthreads.l06;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;

/**
 * The database has a slow day: a query takes 50 ms. 300 quote requests arrive at once, one virtual
 * thread each. A Semaphore of 10 permits is in front of the database. The demo runs the burst two
 * times: the request waits for a permit with no limit, and then for 200 ms at most.
 *
 * <p>Args: the number of requests (default 300), the deadline in ms (default 200).
 */
public class DeadlineDemo {
    static final int QUERY_MS = 50;
    static final int RATE_CALL_MS = 100;

    /** One request. Returns its time in ms, or the same number as a negative value for a "busy" answer. */
    static long handle(Semaphore dbPermits, long deadlineMs) throws InterruptedException {
        long start = System.nanoTime();
        if (deadlineMs < 0) {
            dbPermits.acquire();                                         // waits as long as necessary
        } else if (!dbPermits.tryAcquire(deadlineMs, TimeUnit.MILLISECONDS)) {
            return -(System.nanoTime() - start) / 1_000_000;             // the answer "busy, try again"
        }
        try {
            Thread.sleep(QUERY_MS);                                      // the query
        } finally {
            dbPermits.release();
        }
        Thread.sleep(RATE_CALL_MS);                                      // the call to the exchange-rate service
        return (System.nanoTime() - start) / 1_000_000;
    }

    static void run(String label, int requests, long deadlineMs) throws Exception {
        Semaphore dbPermits = new Semaphore(10, true);
        int ok = 0, busy = 0;
        long slowestOk = 0, slowestBusy = 0;
        try (ExecutorService perRequest = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<Long>> answers = new ArrayList<>();
            Callable<Long> request = () -> handle(dbPermits, deadlineMs);
            for (int i = 0; i < requests; i++) answers.add(perRequest.submit(request));
            for (Future<Long> answer : answers) {
                long ms = answer.get();
                if (ms >= 0) {
                    ok++;
                    slowestOk = Math.max(slowestOk, ms);
                } else {
                    busy++;
                    slowestBusy = Math.max(slowestBusy, -ms);
                }
            }
        }
        System.out.printf("%-22s ok %3d, slowest %,5d ms   busy %3d, slowest %,4d ms%n",
                label, ok, slowestOk, busy, slowestBusy);
    }

    public static void main(String[] args) throws Exception {
        int requests = args.length > 0 ? Integer.parseInt(args[0]) : 300;
        long deadlineMs = args.length > 1 ? Long.parseLong(args[1]) : 200;
        run("acquire()", requests, -1);
        run("tryAcquire(" + deadlineMs + " ms)", requests, deadlineMs);
    }
}

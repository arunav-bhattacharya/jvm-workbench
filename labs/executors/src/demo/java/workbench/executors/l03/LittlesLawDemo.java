package workbench.executors.l03;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.LongAdder;

/**
 * 200 requests that each wait 50 ms for a slow web service, on pools of 5, 10, 20 and 40 threads.
 * The demo measures W, the average time that a request holds a thread. Little's law predicts
 * throughput = threads / W. Pass "db" to make every request also hold one of only 10 database
 * connections while it waits.
 */
public class LittlesLawDemo {
    public static void main(String[] args) throws Exception {
        boolean db = args.length > 0 && args[0].equals("db");
        Semaphore connections = new Semaphore(10);          // a 10-connection pool, when "db" is on
        int requests = 200;
        System.out.println("threads     measured   time on a thread   threads / time");
        for (int threads : new int[] {5, 10, 20, 40}) {
            LongAdder held = new LongAdder();               // the time that all requests held a thread, in ns
            long t0 = System.nanoTime();
            try (ExecutorService pool = Executors.newFixedThreadPool(threads)) {
                for (int i = 0; i < requests; i++) {
                    pool.execute(() -> {
                        long start = System.nanoTime();
                        try {
                            if (db) connections.acquire();
                            try {
                                Thread.sleep(50);           // the call to the slow web service
                            } finally {
                                if (db) connections.release();
                            }
                        } catch (InterruptedException e) {
                            Thread.currentThread().interrupt();
                        }
                        held.add(System.nanoTime() - start);
                    });
                }
            }
            double seconds = (System.nanoTime() - t0) / 1e9;
            double w = held.sum() / 1e9 / requests;         // W: the average time on a thread, in seconds
            System.out.printf("%7d %6.0f req/s %15.0f ms %10.0f req/s%n", threads, requests / seconds, w * 1000, threads / w);
        }
    }
}

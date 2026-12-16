// Java equivalent with virtual threads: one for each request, and a timed tryAcquire as the deadline
package workbench.quotes.l03;

import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * A load test in real time: a steady stream of requests for 5 seconds, to a service that can answer 200 a second.
 * The argument is the number of requests a second (400 with no argument).
 */
public class LoadDemoJava {
    static final int SECONDS = 5;

    static long ms(long since) { return (System.nanoTime() - since) / 1_000_000; }

    static void load(int perSecond, Integer maxInFlight) throws InterruptedException {
        Semaphore courier = new Semaphore(10, true);                  // 10 calls at a time, 50 ms each: 200 a second
        Semaphore door = maxInFlight == null ? null : new Semaphore(maxInFlight);
        ConcurrentLinkedQueue<Long> live = new ConcurrentLinkedQueue<>();   // the time of each live answer
        AtomicInteger late = new AtomicInteger(), busy = new AtomicInteger();
        long begin = System.nanoTime();
        try (ExecutorService vthreads = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < perSecond * SECONDS; i++) {
                long wait = i * 1_000L / perSecond - ms(begin);        // a steady stream: it does not wait for answers
                if (wait > 0) Thread.sleep(wait);
                vthreads.submit(() -> {
                    long start = System.nanoTime();
                    if (door != null && !door.tryAcquire()) { busy.incrementAndGet(); return null; }
                    try {
                        boolean inTime = false;
                        if (courier.tryAcquire(300, TimeUnit.MILLISECONDS)) {
                            try { Thread.sleep(Math.min(50, Math.max(0, 300 - ms(start)))); } finally { courier.release(); }
                            inTime = ms(start) < 300;                    // at the deadline the call ends, as in Kotlin
                        }
                        if (inTime) live.add(ms(start)); else late.incrementAndGet();
                    } finally {
                        if (door != null) door.release();
                    }
                    return null;
                });
            }
        }
        List<Long> times = live.stream().sorted().toList();
        System.out.printf("%-9s  live: %4d (%3d a second)   late: %4d   busy: %4d   live answers: p50 %3d ms, p99 %3d ms%n",
                maxInFlight == null ? "no door" : "door " + maxInFlight, times.size(), times.size() / SECONDS, late.get(), busy.get(),
                times.get(times.size() / 2), times.get(times.size() * 99 / 100));
    }

    public static void main(String[] args) throws InterruptedException {
        int perSecond = args.length > 0 ? Integer.parseInt(args[0]) : 400;
        load(200, null);                                               // the first run only warms up the JVM
        System.out.println(perSecond + " requests a second for " + SECONDS + " s, deadline 300 ms:");
        for (Integer maxInFlight : new Integer[] {null, 50, 20}) load(perSecond, maxInFlight);
    }
}

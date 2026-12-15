package workbench.ledger.l03.demo;

import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.Semaphore;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/**
 * 400 requests a second for 3 seconds, each on its own virtual thread. Pass "outage" to slow the
 * safety service to 2 s, or "recover" to slow it for the first second only. A second argument
 * "nocancel" leaves out the interrupt at the deadline.
 */
public class SafetyOutageDemoJava {
    static final long BUDGET_NANOS = 300_000_000L;          // every request answers within 300 ms
    static final long SMALL_AMOUNT_CENTS = 5_000L;          // the small-amount rule: up to 50.00 is let through
    static final Semaphore permits = new Semaphore(20);     // the safety bulkhead
    static final AtomicInteger inFlight = new AtomicInteger(), mostInFlight = new AtomicInteger();
    static final Map<String, LongAdder> verdicts = new ConcurrentHashMap<>();
    static final AtomicLong slowestMs = new AtomicLong();
    static final LongAdder gotPermit = new LongAdder();     // safety calls that got a permit
    static boolean cancelAtDeadline = true;
    static long startNanos, slowForMs;                      // the safety service is slow for the first slowForMs

    // the safety call, on its own virtual thread: a permit first, then the remote call
    static boolean safetyCall(long deadline) throws Exception {
        if (!permits.tryAcquire(deadline - System.nanoTime(), TimeUnit.NANOSECONDS)) throw new TimeoutException("no permit");
        try {
            gotPermit.increment();
            mostInFlight.accumulateAndGet(inFlight.incrementAndGet(), Math::max);
            try {
                boolean slow = (System.nanoTime() - startNanos) / 1_000_000 < slowForMs;
                Thread.sleep(slow ? 2_000 : 20);            // the safety service; an interrupt ends it early
            } finally {
                inFlight.decrementAndGet();
            }
            return true;
        } finally {
            permits.release();
        }
    }

    static String screen(long cents) throws InterruptedException {
        long deadline = System.nanoTime() + BUDGET_NANOS;
        ExecutorService perCall = Executors.newVirtualThreadPerTaskExecutor();
        Future<Boolean> call = perCall.submit(() -> safetyCall(deadline));
        try {
            return call.get(deadline - System.nanoTime(), TimeUnit.NANOSECONDS) ? "approved" : "declined";
        } catch (TimeoutException e) {                      // our deadline passed first
            if (cancelAtDeadline) call.cancel(true);        // interrupt the call: it holds a permit
            return fallback(cents);
        } catch (ExecutionException e) {                    // no permit before the deadline
            return fallback(cents);
        } finally {
            if (cancelAtDeadline) perCall.close();          // wait until the thread of the call has ended
            else perCall.shutdown();                        // "nocancel": the call runs on, with its permit
        }
    }

    static String fallback(long cents) {
        return cents <= SMALL_AMOUNT_CENTS ? "let through" : "timed out";
    }

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "normal";
        slowForMs = mode.equals("outage") ? 1_000_000 : mode.equals("recover") ? 1_000 : 0;
        startNanos = System.nanoTime();
        cancelAtDeadline = !(args.length > 1 && args[1].equals("nocancel"));
        try (ExecutorService perRequest = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int round = 0; round < 300; round++) {     // 300 rounds of 4 requests, 10 ms apart
                for (int i = 0; i < 4; i++) {
                    long cents = 1 + ThreadLocalRandom.current().nextLong(20_000);
                    perRequest.execute(() -> {
                        long t0 = System.nanoTime();
                        try {
                            verdicts.computeIfAbsent(screen(cents), k -> new LongAdder()).increment();
                        } catch (InterruptedException e) {
                            return;
                        }
                        slowestMs.accumulateAndGet((System.nanoTime() - t0) / 1_000_000, Math::max);
                    });
                }
                Thread.sleep(10);
            }
        }
        String service = mode.equals("outage") ? "2000 ms" : mode.equals("recover") ? "2000 ms in the first second, then 20 ms" : "20 ms";
        System.out.printf("safety service takes %s%s: %s%n", service,
                cancelAtDeadline ? "" : ", no interrupt at the deadline", new TreeMap<>(verdicts));
        System.out.printf("most safety calls in flight: %d, slowest reply: %d ms%n", mostInFlight.get(), slowestMs.get());
        System.out.printf("safety calls that got a permit: %,d of 1,200%n", gotPermit.sum());
    }
}

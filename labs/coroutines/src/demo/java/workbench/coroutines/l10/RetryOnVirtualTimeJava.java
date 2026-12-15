// Java equivalent of RetryOnVirtualTime.kt. The retry gets its timer as a parameter: a real timer in the
// program, and a clock that jumps in the test.
package workbench.coroutines.l10;

import java.io.IOException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.concurrent.Callable;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

public class RetryOnVirtualTimeJava {
    interface Timer { void after(long ms, Runnable run); }

    static final class VirtualClock implements Timer {
        private record Task(long at, long order, Runnable run) { }
        private final PriorityQueue<Task> queue = new PriorityQueue<>(Comparator.comparingLong(Task::at).thenComparingLong(Task::order));
        private long now, order;

        long now() { return now; }
        public void after(long ms, Runnable run) { queue.add(new Task(now + ms, order++, run)); }
        void advanceTimeBy(long ms) {
            long end = now + ms;
            while (!queue.isEmpty() && queue.peek().at() <= end) { Task next = queue.poll(); now = next.at(); next.run().run(); }
            now = end;
        }
        void advanceUntilIdle() { while (!queue.isEmpty()) advanceTimeBy(queue.peek().at() - now); }
    }

    /** 5 attempts at most, with waits of 200, 400, 800 and 1,600 ms. A cancel of the result stops the retries. */
    static CompletableFuture<String> orderWithRetry(Timer timer, Callable<String> call) {
        CompletableFuture<String> result = new CompletableFuture<>();
        attempt(timer, call, result, 1, 200);
        return result;
    }

    private static void attempt(Timer timer, Callable<String> call, CompletableFuture<String> result, int n, long wait) {
        if (result.isCancelled()) return;
        try {
            result.complete(call.call());
        } catch (IOException e) {
            if (n == 5) result.completeExceptionally(e);
            else timer.after(wait, () -> attempt(timer, call, result, n + 1, wait * 2));
        } catch (Exception e) {
            result.completeExceptionally(e);
        }
    }

    public static void main(String[] args) {
        // 1. A test on real time
        Timer real = (ms, run) -> CompletableFuture.delayedExecutor(ms, TimeUnit.MILLISECONDS).execute(run);
        long t0 = System.nanoTime();
        List<Long> realAt = new ArrayList<>();
        orderWithRetry(real, () -> {
            realAt.add((System.nanoTime() - t0) / 1_000_000);
            if (realAt.size() < 4) throw new IOException("busy");
            return "ticket 42";
        }).join();
        System.out.println("real timer:    attempts at " + realAt + " real ms, the test took " + (System.nanoTime() - t0) / 1_000_000 + " real ms");

        // 2. The same test on a clock that jumps
        long t1 = System.nanoTime();
        VirtualClock clock = new VirtualClock();
        List<Long> virtualAt = new ArrayList<>();
        CompletableFuture<String> order = orderWithRetry(clock, () -> {
            virtualAt.add(clock.now());
            if (virtualAt.size() < 4) throw new IOException("busy");
            return "ticket 42";
        });
        clock.advanceUntilIdle();
        order.join();
        System.out.println("virtual clock: attempts at " + virtualAt + " virtual ms, the test took " + (System.nanoTime() - t1) / 1_000_000 + " real ms");

        // 3. A cancel in the wait after attempt 2 must stop the retries
        VirtualClock second = new VirtualClock();
        int[] calls = {0};
        CompletableFuture<String> busy = orderWithRetry(second, () -> { calls[0]++; throw new IOException("busy"); });
        second.advanceTimeBy(300);
        busy.cancel(false);
        second.advanceUntilIdle();
        System.out.println("cancel at 300 ms: " + calls[0] + " attempts");
    }
}

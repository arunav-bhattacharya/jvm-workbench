// Java equivalent of BackgroundPoller.kt, with a small test clock. A task that never ends keeps the queue
// of the clock full. The test must cancel it, which is the work that backgroundScope does in Kotlin.
package workbench.coroutines.l10;

import java.util.Comparator;
import java.util.PriorityQueue;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;

public class BackgroundPollerJava {
    static final class VirtualClock {
        private record Task(long at, long order, Runnable run) { }
        private final PriorityQueue<Task> queue = new PriorityQueue<>(Comparator.comparingLong(Task::at).thenComparingLong(Task::order));
        private long now, order;

        long now() { return now; }
        void after(long ms, Runnable run) { queue.add(new Task(now + ms, order++, run)); }
        /** Runs the task again each `ms`, until the flag that it returns is true. */
        AtomicBoolean every(long ms, Runnable run) {
            AtomicBoolean cancelled = new AtomicBoolean();
            after(ms, new Runnable() {
                public void run() { if (!cancelled.get()) { run.run(); after(ms, this); } }
            });
            return cancelled;
        }
        void advanceTimeBy(long ms) {
            long end = now + ms;
            while (!queue.isEmpty() && queue.peek().at() <= end) { Task next = queue.poll(); now = next.at(); next.run().run(); }
            now = end;
        }
        /** Returns false when the queue is not empty after `limit` tasks. */
        boolean advanceUntilIdle(long limit) {
            for (long done = 0; !queue.isEmpty(); done++) {
                if (done == limit) return false;
                Task next = queue.poll(); now = next.at(); next.run().run();
            }
            return true;
        }
    }

    public static void main(String[] args) {
        VirtualClock clock = new VirtualClock();
        AtomicLong polls = new AtomicLong();
        AtomicBoolean cancelled = clock.every(1_000, polls::incrementAndGet);
        clock.advanceTimeBy(5_500);
        System.out.println("the poller: " + polls + " polls after advanceTimeBy(5_500)");

        boolean idle = clock.advanceUntilIdle(1_000_000);
        System.out.printf("not cancelled: idle = %b after %,d polls, virtual %,d ms%n", idle, polls.get(), clock.now());

        cancelled.set(true);   // the test cancels the poller
        idle = clock.advanceUntilIdle(1_000_000);
        System.out.printf("cancelled:     idle = %b after %,d polls%n", idle, polls.get());
    }
}

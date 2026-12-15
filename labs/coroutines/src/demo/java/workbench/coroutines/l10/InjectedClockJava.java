// Java equivalent of InjectedClock.kt. The bakery gets its timer as a parameter. The program gives it a
// real timer, and a test gives it a clock that jumps.
package workbench.coroutines.l10;

import java.util.Comparator;
import java.util.PriorityQueue;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

public class InjectedClockJava {
    /** The one thing that the bakery needs from a clock. */
    interface Timer { void after(long ms, Runnable run); }

    static final class VirtualClock implements Timer {
        private record Task(long at, long order, Runnable run) { }
        private final PriorityQueue<Task> queue = new PriorityQueue<>(Comparator.comparingLong(Task::at).thenComparingLong(Task::order));
        private long now, order;

        long now() { return now; }
        public void after(long ms, Runnable run) { queue.add(new Task(now + ms, order++, run)); }
        void advanceUntilIdle() {
            while (!queue.isEmpty()) {
                Task next = queue.poll();
                now = next.at();
                next.run().run();
            }
        }
    }

    /** The bakery answers after one second. */
    record Bakery(Timer timer) {
        CompletableFuture<String> order(String bread) {
            CompletableFuture<String> ticket = new CompletableFuture<>();
            timer.after(1_000, () -> ticket.complete("ticket for " + bread));
            return ticket;
        }
    }

    public static void main(String[] args) {
        Timer real = (ms, run) -> CompletableFuture.delayedExecutor(ms, TimeUnit.MILLISECONDS).execute(run);
        VirtualClock clock = new VirtualClock();

        long t0 = System.nanoTime();
        String ticket = new Bakery(real).order("rye").join();                 // waits for one real second
        System.out.printf("real timer:     %s, virtual %4d ms, real %4d ms%n", ticket, clock.now(), (System.nanoTime() - t0) / 1_000_000);

        t0 = System.nanoTime();
        CompletableFuture<String> order = new Bakery(clock).order("rye");
        clock.advanceUntilIdle();                                             // the clock jumps to 1,000 ms
        System.out.printf("virtual clock:  %s, virtual %4d ms, real %4d ms%n", order.join(), clock.now(), (System.nanoTime() - t0) / 1_000_000);
    }
}

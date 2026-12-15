// Java equivalent of VirtualTime.kt. The JDK has no test clock, so this file has a small one:
// a queue of tasks in the order of their time, and a clock that jumps to the next task.
package workbench.coroutines.l10;

import java.util.Comparator;
import java.util.PriorityQueue;

public class VirtualTimeJava {
    /** A clock that does not tick. advanceUntilIdle() runs each task, and jumps to the time of the task. */
    static final class VirtualClock {
        private record Task(long at, long order, Runnable run) { }
        private final PriorityQueue<Task> queue = new PriorityQueue<>(Comparator.comparingLong(Task::at).thenComparingLong(Task::order));
        private long now, order;

        long now() { return now; }
        void after(long ms, Runnable run) { queue.add(new Task(now + ms, order++, run)); }
        void advanceUntilIdle() {
            while (!queue.isEmpty()) {
                Task next = queue.poll();
                now = next.at();
                next.run().run();
            }
        }
    }

    static void rehearse(int round) {
        long realStart = System.nanoTime();
        VirtualClock clock = new VirtualClock();
        java.util.function.Consumer<String> log = what -> {
            if (round == 1) System.out.printf("virtual %5d ms (real %4d ms)  %s%n", clock.now(), (System.nanoTime() - realStart) / 1_000_000, what);
        };
        // the soup, and then the bread
        clock.after(1_000, () -> {
            log.accept("soup simmered");
            clock.after(200, () -> {
                log.accept("soup seasoned");
                clock.after(2_000, () -> log.accept("bread baked"));
            });
        });
        // the roast
        clock.after(3_000, () -> {
            log.accept("roast cooked");
            clock.after(500, () -> log.accept("roast rested"));
        });
        clock.advanceUntilIdle();
        System.out.printf("round %d: %d virtual ms took %d ms of real time%n", round, clock.now(), (System.nanoTime() - realStart) / 1_000_000);
    }

    public static void main(String[] args) {
        rehearse(1);
        rehearse(2);
    }
}

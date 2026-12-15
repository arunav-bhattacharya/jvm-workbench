package workbench.executors.l08;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.RecursiveTask;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.LongAdder;
import java.util.stream.Collectors;

/**
 * Card fees on 2,000,000 payments, on a ForkJoinPool with 4 workers.
 * Args: [right|wrong|late|nofork|invokeall] [threshold].
 */
public class WorkStealingDemo {
    static final Map<String, LongAdder> LEAVES = new ConcurrentHashMap<>();
    static final AtomicInteger RUNNING = new AtomicInteger();          // the leaves that run now
    static final AtomicInteger MOST_AT_ONCE = new AtomicInteger();     // the most leaves that ran at the same time
    static final Queue<Integer> STOLEN = new ConcurrentLinkedQueue<>();   // the size of each task that a thief took

    static long fee(long amountCents) {
        long h = amountCents;
        for (int i = 0; i < 100; i++) h = (h * 31 + i) % 1_000_003;   // stands in for real fee rules
        return amountCents * 29 / 1_000 + 30 + h % 2;
    }

    static final class Fees extends RecursiveTask<Long> {
        final long[] amounts;
        final int from, to, threshold;
        final String order;
        Thread madeBy;                                 // the worker that made this task in a split

        Fees(long[] amounts, int from, int to, int threshold, String order) {
            this.amounts = amounts;
            this.from = from;
            this.to = to;
            this.threshold = threshold;
            this.order = order;
        }

        @Override
        protected Long compute() {
            if (madeBy != null && madeBy != Thread.currentThread()) STOLEN.add(to - from);   // a thief runs this task
            if (to - from <= threshold) {                                                    // a leaf: add it up
                LEAVES.computeIfAbsent(Thread.currentThread().getName(), k -> new LongAdder()).increment();
                MOST_AT_ONCE.accumulateAndGet(RUNNING.incrementAndGet(), Math::max);
                try {
                    long sum = 0;
                    for (int i = from; i < to; i++) sum += fee(amounts[i]);
                    return sum;
                } finally {
                    RUNNING.decrementAndGet();
                }
            }
            int mid = (from + to) >>> 1;
            Fees left = new Fees(amounts, from, mid, threshold, order);
            Fees right = new Fees(amounts, mid, to, threshold, order);
            left.madeBy = right.madeBy = Thread.currentThread();
            switch (order) {
                case "wrong" -> {                          // join before compute
                    left.fork();
                    long leftFees = left.join();           // waits for the left half, and the right half did not start
                    return leftFees + right.compute();
                }
                case "late" -> {                           // compute before fork
                    long rightFees = right.compute();
                    left.fork();
                    return left.join() + rightFees;
                }
                case "nofork" -> {                         // no fork: plain calls
                    return left.compute() + right.compute();
                }
                case "invokeall" -> {                      // the JDK forks one task, runs the other one and waits for the two
                    invokeAll(left, right);
                    return left.join() + right.join();
                }
                default -> {                               // right: fork, compute, join
                    left.fork();                           // the left half goes on the deque of this worker
                    long rightFees = right.compute();      // this worker does the right half; a thief can take the left half
                    return left.join() + rightFees;
                }
            }
        }
    }

    public static void main(String[] args) {
        String order = args.length > 0 ? args[0] : "right";
        int threshold = args.length > 1 ? Integer.parseInt(args[1]) : 50_000;
        long[] amounts = new long[2_000_000];
        for (int i = 0; i < amounts.length; i++) amounts[i] = 100 + (i * 7919L) % 250_000;

        long s0 = System.nanoTime();
        long expected = 0;
        for (long a : amounts) expected += fee(a);                    // one thread, for comparison
        System.out.printf("one thread:  %,d ms%n", (System.nanoTime() - s0) / 1_000_000);

        try (ForkJoinPool pool = new ForkJoinPool(4)) {
            long t0 = System.nanoTime();
            long total = pool.submit(new Fees(amounts, 0, amounts.length, threshold, order)).join();
            long ms = (System.nanoTime() - t0) / 1_000_000;
            new TreeMap<>(LEAVES).forEach((thread, n) -> System.out.printf("%-24s %4d leaves%n", thread, n.sum()));
            System.out.printf("%s order, threshold %,d: %,d ms, same total: %b%n", order, threshold, ms, total == expected);
            List<Integer> sizes = STOLEN.stream().sorted(Comparator.reverseOrder()).toList();
            System.out.printf("tasks that a thief took: %d%s%n", sizes.size(), sizes.isEmpty() ? "" : ", the largest: "
                    + sizes.stream().limit(5).map(n -> String.format("%,d", n)).collect(Collectors.joining(", ")) + " payments");
            System.out.printf("most leaves at the same time: %d%n", MOST_AT_ONCE.get());
        }
    }
}

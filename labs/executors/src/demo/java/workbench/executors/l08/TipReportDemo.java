package workbench.executors.l08;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

/** The tip report of the year: 400,000 sales of 40 waiters, and the name of each waiter from a slow service. */
public class TipReportDemo {
    record Sale(String waiter, long tipCents) {}

    static long sink;                                  // uses each result, so the JIT compiler keeps the work

    /** A call to the staff service: it waits 20 ms. */
    static String staffName(String id) {
        try {
            Thread.sleep(20);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return "Name of " + id;
    }

    static long total(Map<String, Long> tips) {
        return tips.values().stream().mapToLong(Long::longValue).sum();
    }

    public static void main(String[] args) {
        List<Sale> sales = IntStream.range(0, 400_000).mapToObj(i -> new Sale("waiter-" + i % 40, 100 + i % 900)).toList();
        long expected = sales.stream().mapToLong(Sale::tipCents).sum();
        System.out.printf("400,000 sales of 40 waiters, the tips are %,d cents%n", expected);

        // 1. one HashMap, many threads
        for (int round = 1; round <= 5; round++) {
            Map<String, Long> shared = new HashMap<>();
            try {
                sales.parallelStream().forEach(s -> shared.merge(s.waiter(), s.tipCents(), Long::sum));
                System.out.printf("shared HashMap, round %d: %,d cents, %.1f%% of the tips%n", round, total(shared), 100.0 * total(shared) / expected);
            } catch (RuntimeException e) {
                System.out.printf("shared HashMap, round %d: threw %s%n", round, e.getClass().getSimpleName());
            }
        }

        // 2. the stream builds the map
        Map<String, Long> tipsByWaiter = sales.parallelStream()
                .collect(Collectors.groupingBy(Sale::waiter, Collectors.summingLong(Sale::tipCents)));
        System.out.printf("groupingBy:              %,d cents, %.1f%% of the tips%n", total(tipsByWaiter), 100.0 * total(tipsByWaiter) / expected);

        // 3. the 40 names: one call of 20 ms for each waiter
        List<String> waiters = List.copyOf(tipsByWaiter.keySet());
        long t = System.nanoTime();
        Map<String, String> inStream = waiters.parallelStream().collect(Collectors.toMap(id -> id, TipReportDemo::staffName));
        System.out.printf("%d names in a parallel stream:    %,5d ms%n", inStream.size(), (System.nanoTime() - t) / 1_000_000);
        try (ExecutorService io = Executors.newFixedThreadPool(40)) {
            t = System.nanoTime();
            Map<String, CompletableFuture<String>> calls = waiters.stream()
                    .collect(Collectors.toMap(id -> id, id -> CompletableFuture.supplyAsync(() -> staffName(id), io)));
            Map<String, String> names = new HashMap<>();
            calls.forEach((id, name) -> names.put(id, name.join()));          // the thread of the report waits
            System.out.printf("%d names on a pool of 40 threads: %,5d ms%n", names.size(), (System.nanoTime() - t) / 1_000_000);
        }
        t = System.nanoTime();
        Map<String, String> inSequence = waiters.stream().collect(Collectors.toMap(id -> id, TipReportDemo::staffName));
        System.out.printf("%d names, one call after the other: %,3d ms%n", inSequence.size(), (System.nanoTime() - t) / 1_000_000);

        // 4. is the parallel stream worth it for the totals? Three rounds; the last one counts
        double sequential = 0, parallel = 0;
        for (int round = 0; round < 3; round++) {
            t = System.nanoTime();
            for (int r = 0; r < 100; r++) {
                sink += sales.stream().collect(Collectors.groupingBy(Sale::waiter, Collectors.summingLong(Sale::tipCents))).size();
            }
            sequential = (System.nanoTime() - t) / 1e6 / 100;
            t = System.nanoTime();
            for (int r = 0; r < 100; r++) {
                sink += sales.parallelStream().collect(Collectors.groupingBy(Sale::waiter, Collectors.summingLong(Sale::tipCents))).size();
            }
            parallel = (System.nanoTime() - t) / 1e6 / 100;
        }
        System.out.printf("groupingBy, mean of 100 runs: sequential %.2f ms, parallel %.2f ms%n", sequential, parallel);
        if (sink == 42) System.out.println(sink);
    }
}

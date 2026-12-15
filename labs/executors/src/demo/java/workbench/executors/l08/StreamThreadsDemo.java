package workbench.executors.l08;

import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.atomic.LongAdder;
import java.util.stream.IntStream;

/** Which threads run a parallel stream? Pass a number to set the parallelism of the common pool. */
public class StreamThreadsDemo {
    static long work(int item) {
        long h = item;
        for (int i = 0; i < 20_000; i++) h = (h * 31 + i) % 1_000_003;   // arithmetic only
        return h;
    }

    public static void main(String[] args) {
        if (args.length > 0) {                         // this property counts only before the first use of the pool
            System.setProperty("java.util.concurrent.ForkJoinPool.common.parallelism", args[0]);
        }
        System.out.printf("cores: %d, parallelism of the common pool: %d%n",
                Runtime.getRuntime().availableProcessors(), ForkJoinPool.getCommonPoolParallelism());

        Map<String, LongAdder> items = new ConcurrentHashMap<>();      // the items that each thread did
        IntStream.range(0, 2_000).parallel().forEach(i -> {
            work(i);
            items.computeIfAbsent(Thread.currentThread().getName(), k -> new LongAdder()).increment();
        });
        long onMain = items.containsKey("main") ? items.get("main").sum() : 0;
        long workers = items.keySet().stream().filter(name -> name.startsWith("ForkJoinPool.commonPool-worker-")).count();
        System.out.printf("the parallel stream ran on %d threads%n", items.size());
        System.out.printf("  main: %,d of 2,000 items%n", onMain);
        System.out.printf("  %d workers of the common pool: %,d of 2,000 items%n", workers, 2_000 - onMain);

        String name = CompletableFuture.supplyAsync(() -> Thread.currentThread().getName()).join();
        System.out.println("supplyAsync with no pool ran on " + name);
    }
}

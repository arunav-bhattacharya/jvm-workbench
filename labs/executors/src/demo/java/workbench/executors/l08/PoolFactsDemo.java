package workbench.executors.l08;

import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.IntStream;

/** Four facts about ForkJoinPool, each with its proof on the screen. */
public class PoolFactsDemo {
    static long work(int item) {
        long h = item;
        for (int i = 0; i < 20_000; i++) h = (h * 31 + i) % 1_000_003;   // arithmetic only
        return h;
    }

    public static void main(String[] args) throws Exception {
        // 1. a parallel stream that starts in a task of your own ForkJoinPool
        try (ForkJoinPool own = new ForkJoinPool(3)) {
            Set<String> threads = own.submit(() -> {
                Set<String> names = ConcurrentHashMap.newKeySet();
                IntStream.range(0, 2_000).parallel().forEach(i -> {
                    work(i);
                    names.add(Thread.currentThread().getName());
                });
                return names;
            }).get();
            System.out.println("1. a parallel stream in a task of ForkJoinPool(3) ran on " + new TreeSet<>(threads));
        }

        // 2. the common pool does not shut down
        ForkJoinPool common = ForkJoinPool.commonPool();
        common.shutdown();
        common.shutdownNow();
        System.out.println("2. after shutdown() and shutdownNow() on the common pool: isShutdown() is " + common.isShutdown()
                + ", and a parallel stream gives " + IntStream.range(0, 1_000).parallel().sum());

        // 3. the task class of a parallel stream
        AtomicReference<StackTraceElement[]> frames = new AtomicReference<>();
        IntStream.range(0, 2_000).parallel().forEach(i -> {
            work(i);
            if (Thread.currentThread().getName().startsWith("ForkJoinPool")) {
                frames.compareAndSet(null, Thread.currentThread().getStackTrace());
            }
        });
        System.out.println("3. a worker in a parallel stream, its frames with a task or a pool:");
        for (StackTraceElement frame : frames.get()) {
            String name = frame.getClassName();
            if (name.contains("Task") || name.contains("Completer") || name.contains("ForkJoin")) {
                System.out.println("     " + name + "." + frame.getMethodName());
            }
        }

        // 4. the scheduler of the virtual threads
        Thread.ofVirtual().start(() -> System.out.println("4. a virtual thread prints itself: " + Thread.currentThread())).join();
    }
}

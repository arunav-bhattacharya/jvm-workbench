package workbench.executors.l09;

import java.lang.management.ManagementFactory;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.stream.IntStream;

/**
 * Bill tasks on a pool, and each one waits for a fetch on the same pool.
 * Args: [hang|race|fixed|inline|twopools] [threads] [tables] [hold]. The default is hang 2 2.
 * hang: each thread gets a bill task before the first fetch starts, as on a busy night. race: no such hold.
 */
public class DeadlockDemo {
    static List<String> fetchLines(String table) {
        return List.of(table + "-1", table + "-2");                      // fast: the speed is not the problem
    }

    static String render(String table, List<String> lines) {
        return table + ": " + lines.size() + " lines";
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length > 0 ? args[0] : "hang";
        int threads = args.length > 1 ? Integer.parseInt(args[1]) : 2;
        int count = args.length > 2 ? Integer.parseInt(args[2]) : 2;
        boolean hold = args.length > 3 && args[3].equals("hold");
        List<String> tables = IntStream.rangeClosed(1, count).mapToObj(i -> "t" + i).toList();
        ExecutorService pool = Executors.newFixedThreadPool(threads, Thread.ofPlatform().name("bills-", 0).factory());
        ExecutorService fetchPool = Executors.newFixedThreadPool(threads, Thread.ofPlatform().name("fetch-", 0).factory());
        long t0 = System.nanoTime();
        try {
            List<String> bills = new ArrayList<>();
            switch (mode) {
                case "fixed" -> {                                         // compose: no thread of the pool waits
                    List<CompletableFuture<String>> all = tables.stream()
                            .map(t -> CompletableFuture.supplyAsync(() -> fetchLines(t), pool)
                                    .thenApply(lines -> render(t, lines)))
                            .toList();
                    for (CompletableFuture<String> bill : all) bills.add(bill.join());   // only the caller waits
                }
                case "inline" -> {                                        // one task does the fetch and the bill
                    List<Future<String>> all = tables.stream()
                            .map(t -> pool.submit(() -> render(t, fetchLines(t))))
                            .toList();
                    for (Future<String> bill : all) bills.add(bill.get());
                }
                case "twopools" -> {                                      // a bill task waits for a task of another pool
                    List<Future<String>> all = tables.stream()
                            .map(t -> pool.submit(() -> render(t, fetchPool.submit(() -> fetchLines(t)).get())))
                            .toList();
                    for (Future<String> bill : all) bills.add(bill.get());
                }
                default -> {
                    hang(pool, tables, Math.min(threads, count), mode.equals("race"), hold);
                    return;
                }
            }
            System.out.printf("%s: %d bills on %d threads after %d ms, the last one is \"%s\"%n",
                    mode, bills.size(), threads, (System.nanoTime() - t0) / 1_000_000, bills.get(bills.size() - 1));
        } finally {
            pool.shutdownNow();                                           // interrupts each get() that still waits
            fetchPool.shutdownNow();
        }
    }

    static void hang(ExecutorService pool, List<String> tables, int threads, boolean race, boolean hold) throws Exception {
        CountDownLatch full = new CountDownLatch(race ? 0 : threads);    // open when each thread has a bill task
        List<Future<String>> bills = tables.stream()
                .map(t -> pool.submit(() -> {
                    full.countDown();
                    full.await();
                    Future<List<String>> lines = pool.submit(() -> fetchLines(t));   // a task in a task, on the same pool
                    return render(t, lines.get());                                   // waits for a task in the queue
                }))
                .toList();
        Thread.sleep(300);
        ThreadPoolExecutor tpe = (ThreadPoolExecutor) pool;
        System.out.printf("after 300 ms: active=%d, queued=%d, completed=%d%n",
                tpe.getActiveCount(), tpe.getQueue().size(), tpe.getCompletedTaskCount());
        Thread.getAllStackTraces().forEach((thread, stack) -> {
            if (thread.getName().equals("bills-0")) {
                for (StackTraceElement frame : stack) {
                    if (frame.getClassName().endsWith("FutureTask") && frame.getMethodName().equals("get")) {
                        System.out.println("bills-0 is " + thread.getState() + " in " + frame.getClassName() + ".get");
                    }
                }
            }
        });
        long[] found = ManagementFactory.getThreadMXBean().findDeadlockedThreads();
        System.out.println("findDeadlockedThreads() finds " + (found == null ? "no deadlock" : found.length + " threads"));
        if (hold) {
            System.out.println("for 30 s, run: jcmd " + ProcessHandle.current().pid() + " Thread.print");
            Thread.sleep(30_000);
        }
        try {
            System.out.println(bills.get(bills.size() - 1).get(2, TimeUnit.SECONDS));
        } catch (TimeoutException e) {
            System.out.printf("after 2 s more: active=%d, queued=%d, completed=%d%n",
                    tpe.getActiveCount(), tpe.getQueue().size(), tpe.getCompletedTaskCount());
            System.out.println("no bill for the last table: each thread waits for a fetch that cannot start");
        }
    }
}

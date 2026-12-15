package workbench.vthreads.l04;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * A small request needs the processor for less than 1 ms. It starts while one calculation for each
 * core runs. First the calculations run on virtual threads, then on a pool of platform threads.
 * Each line shows how long the small request waited before its first line ran.
 *
 * <p>Args: the time of one calculation in ms. Default: 1000.
 */
public class BusyCarriersDemo {
    public static void main(String[] args) throws Exception {
        long ms = args.length > 0 ? Long.parseLong(args[0]) : 1000;
        int cores = Runtime.getRuntime().availableProcessors();
        calculate(50);                                   // warm up the JIT once

        // 1. each calculation on its own virtual thread: the calculations hold all carriers
        try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < cores; i++) perTask.execute(() -> calculate(ms));
            Thread.sleep(20);                            // main is a platform thread
            System.out.printf("%d calculations on virtual threads:      the small request waited %,5d ms%n", cores, smallRequest());
        }

        // 2. each virtual thread gives its calculation to a pool of platform threads, and waits in get()
        try (ExecutorService cpu = Executors.newFixedThreadPool(cores);
             ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < cores; i++) {
                perTask.execute(() -> {
                    try {
                        cpu.submit(() -> calculate(ms)).get();   // the virtual thread unmounts here
                    } catch (Exception e) {
                        throw new IllegalStateException(e);
                    }
                });
            }
            Thread.sleep(20);
            System.out.printf("%d calculations on a platform pool:      the small request waited %,5d ms%n", cores, smallRequest());
        }
    }

    /** Starts one virtual thread, and returns the time before its first line ran, in ms. */
    static long smallRequest() throws InterruptedException {
        long t0 = System.nanoTime();
        long[] waited = new long[1];
        Thread request = Thread.ofVirtual().start(() -> waited[0] = (System.nanoTime() - t0) / 1_000_000);
        request.join();
        return waited[0];
    }

    /** Calculates for about {@code ms} milliseconds, and never blocks. */
    static long calculate(long ms) {
        long end = System.nanoTime() + ms * 1_000_000, x = 1;
        while (System.nanoTime() < end) x = x * 31 + 7;
        return x;
    }
}

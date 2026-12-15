package workbench.concurrency.l01;

/** Starts threads that only wait, and times them. Argument: the number of threads (100 by default). */
public class WaitingThreads {
    public static void main(String[] args) throws InterruptedException {
        int n = args.length > 0 ? Integer.parseInt(args[0]) : 100;
        System.out.println("cores: " + Runtime.getRuntime().availableProcessors());
        for (int round = 1; round <= 3; round++) {
            long t0 = System.nanoTime();
            Thread[] ts = new Thread[n];
            for (int i = 0; i < n; i++) {
                ts[i] = new Thread(() -> {
                    try {
                        Thread.sleep(120);           // stands for a slow service: the thread waits and uses no core
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    }
                });
                ts[i].start();
            }
            for (Thread t : ts) t.join();
            System.out.printf("round %d: %,d threads, each waits 120 ms: %,d ms in total%n",
                    round, n, (System.nanoTime() - t0) / 1_000_000);
        }
    }
}

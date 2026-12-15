package workbench.concurrency.l01;

/** Adds 10,000 sales in two ways: in one loop on main, and with a new thread for each sale. */
public class ThreadCost {
    public static void main(String[] args) throws InterruptedException {
        int n = args.length > 0 ? Integer.parseInt(args[0]) : 10_000;
        long[] amounts = new long[n];
        for (int i = 0; i < n; i++) amounts[i] = i % 100 + 1;
        long[] total = new long[1];
        for (int round = 1; round <= 3; round++) {
            total[0] = 0;
            long t0 = System.nanoTime();
            for (int i = 0; i < n; i++) total[0] += amounts[i];              // 1. one loop on main
            long loopMicros = (System.nanoTime() - t0) / 1_000;

            total[0] = 0;
            t0 = System.nanoTime();
            for (int i = 0; i < n; i++) {                                    // 2. a new thread for each sale
                int k = i;
                Thread t = new Thread(() -> total[0] += amounts[k]);
                t.start();
                t.join();
            }
            long threadMicros = (System.nanoTime() - t0) / 1_000;
            System.out.printf("round %d: one loop %,d microseconds; one thread for each sale %,d ms, about %d microseconds for each thread%n",
                    round, loopMicros, threadMicros / 1_000, threadMicros / n);
        }
    }
}

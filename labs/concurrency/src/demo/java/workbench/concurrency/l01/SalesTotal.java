package workbench.concurrency.l01;

/** Adds 1,000,000 sales on four threads, five times. Argument: run, start, or join (the default). */
public class SalesTotal {
    static final int SALES = 1_000_000, WORKERS = 4;

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "join";
        long[] amounts = new long[SALES];
        long correct = 0;
        for (int i = 0; i < SALES; i++) {
            amounts[i] = i % 100 + 1;                // a sale of 1 to 100 cents
            correct += amounts[i];
        }
        for (int run = 1; run <= 5; run++) {
            long[] partial = new long[WORKERS];      // one slot for each worker
            Thread[] workers = new Thread[WORKERS];
            boolean names = run == 1;                // print the thread names in the first run only
            for (int w = 0; w < WORKERS; w++) {
                int slot = w;
                workers[w] = new Thread(() -> {
                    long sum = 0;
                    for (int i = slot * SALES / WORKERS; i < (slot + 1) * SALES / WORKERS; i++) sum += amounts[i];
                    partial[slot] = sum;
                    if (names) System.out.println("  slice " + slot + " summed on " + Thread.currentThread().getName());
                }, "sales-worker-" + w);
                if (mode.equals("run")) workers[w].run();        // a plain call: no new thread
                else workers[w].start();                         // a new thread calls run()
            }
            if (mode.equals("join")) for (Thread t : workers) t.join();   // wait for each worker

            long total = 0;
            for (long p : partial) total += p;
            System.out.printf("run %d: total %,d of %,d%n", run, total, correct);

            if (mode.equals("start")) for (Thread t : workers) t.join(); // too late for the total above
        }
    }
}

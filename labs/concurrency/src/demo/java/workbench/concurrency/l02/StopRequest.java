package workbench.concurrency.l02;

/** interrupt() wakes a thread that sleeps. A busy thread gets only the flag, and must look at it. */
public class StopRequest {
    public static void main(String[] args) throws InterruptedException {
        long t0 = System.nanoTime();
        Thread sleeper = new Thread(() -> {
            try {
                Thread.sleep(10_000);
                System.out.printf("%5d ms  sleeper: slept the full 10 seconds%n", ms(t0));
            } catch (InterruptedException e) {
                System.out.printf("%5d ms  sleeper: sleep() threw InterruptedException%n", ms(t0));
            }
        }, "sleeper");
        Thread looks = new Thread(() -> {
            long batches = 0;
            while (!Thread.currentThread().isInterrupted()) {        // looks at the flag after each batch
                batch();
                batches++;
            }
            System.out.printf("%5d ms  looks:   saw the flag after %,d batches, and stopped%n", ms(t0), batches);
        }, "looks");
        Thread deaf = new Thread(() -> {
            int done = 0;
            while (done < 20_000) {                                  // never sleeps, never looks at the flag
                batch();
                done++;
            }
            System.out.printf("%5d ms  deaf:    ended after %,d of 20,000 batches, flag is %b%n",
                    ms(t0), done, Thread.currentThread().isInterrupted());
        }, "deaf");
        sleeper.start(); looks.start(); deaf.start();

        Thread.sleep(200);
        System.out.printf("%5d ms  main:    interrupt() on the three threads%n", ms(t0));
        sleeper.interrupt(); looks.interrupt(); deaf.interrupt();
        sleeper.join(); looks.join(); deaf.join();
    }

    static volatile long sink;

    static void batch() {                                            // a short piece of busy work
        long sum = 0;
        for (int i = 0; i < 100_000; i++) sum += (i * 31L) % 7;
        sink = sum;
    }

    static long ms(long t0) {
        return (System.nanoTime() - t0) / 1_000_000;
    }
}

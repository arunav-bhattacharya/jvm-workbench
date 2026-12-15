package workbench.concurrency.l02;

import java.time.Duration;

/** join(timeout) stops the wait at its limit; join() waits for the end and makes the result visible. */
public class JoinWithTimeout {
    static long priceCents;                // plain field: join() is what makes the write visible

    public static void main(String[] args) throws InterruptedException {
        long limitMillis = args.length > 0 ? Long.parseLong(args[0]) : 100;
        long t0 = System.nanoTime();
        Thread fetch = new Thread(() -> {
            sleepQuietly(500);             // stands for a slow web service that replies after 500 ms
            priceCents = 10_842;
        }, "price-fetch");
        fetch.start();

        boolean ended = fetch.join(Duration.ofMillis(limitMillis));   // JDK 19+: true if the thread ended
        System.out.printf("%4d ms: join(%d ms) returned: ended=%b, alive=%b, price=%d%n",
                ms(t0), limitMillis, ended, fetch.isAlive(), priceCents);

        fetch.join();                      // no limit: wait for the end
        System.out.printf("%4d ms: join() returned:        alive=%b, price=%d%n", ms(t0), fetch.isAlive(), priceCents);
    }

    static long ms(long t0) {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    static void sleepQuietly(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}

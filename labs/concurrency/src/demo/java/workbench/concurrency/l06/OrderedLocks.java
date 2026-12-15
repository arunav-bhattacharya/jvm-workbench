package workbench.concurrency.l06;

import java.util.concurrent.atomic.AtomicInteger;

/** 200,000 opposite transfers with one global lock order. Try -Pargs=argument for the order of the arguments. */
public class OrderedLocks {
    record Acct(int id, long[] balance) {}

    static final AtomicInteger done = new AtomicInteger();

    public static void main(String[] args) throws InterruptedException {
        boolean ordered = !(args.length > 0 && args[0].equals("argument"));
        Acct a = new Acct(1, new long[] {1_000_000});
        Acct b = new Acct(2, new long[] {1_000_000});
        Thread t1 = new Thread(() -> { for (int i = 0; i < 100_000; i++) move(a, b, 1, ordered); }, "A-to-B");
        Thread t2 = new Thread(() -> { for (int i = 0; i < 100_000; i++) move(b, a, 1, ordered); }, "B-to-A");
        t1.setDaemon(true);                  // daemon, so the JVM can exit after a deadlock
        t2.setDaemon(true);
        long t0 = System.nanoTime();
        t1.start();
        t2.start();
        t1.join(3_000);                      // wait 3 seconds at most
        t2.join(100);
        if (t1.isAlive() || t2.isAlive()) {
            System.out.printf("stopped after %,d transfers: A-to-B is %s, B-to-A is %s%n",
                    done.get(), t1.getState(), t2.getState());
        } else {
            System.out.printf("200,000 opposite transfers in %d ms, total still %,d%n",
                    (System.nanoTime() - t0) / 1_000_000, a.balance()[0] + b.balance()[0]);
        }
    }

    static void move(Acct from, Acct to, long cents, boolean ordered) {
        Acct first = from, second = to;      // the order of the arguments
        if (ordered && to.id() < from.id()) {
            first = to;                      // lower id first, whatever the direction
            second = from;
        }
        synchronized (first) {
            synchronized (second) {
                from.balance()[0] -= cents;
                to.balance()[0] += cents;
                done.incrementAndGet();
            }
        }
    }
}

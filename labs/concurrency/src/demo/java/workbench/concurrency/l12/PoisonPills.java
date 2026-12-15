package workbench.concurrency.l12;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Closing time in the kitchen: two waiters (producers), three cooks (consumers), one rail with room for 4 tickets.
 * As is: one pill for each cook, after the last waiter ended.
 * -Pargs=onepill : one pill for the three cooks.
 * -Pargs=early   : three pills, put while the waiters still work.
 */
public class PoisonPills {
    @SuppressWarnings("StringOperationCanBeSimplified")
    static final String PILL = new String("PILL");             // a new object: compared by identity

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "pills";
        BlockingQueue<String> rail = new ArrayBlockingQueue<>(4);
        AtomicInteger cooked = new AtomicInteger();
        List<Thread> cooks = new ArrayList<>();
        for (int c = 0; c < 3; c++) {
            Thread t = new Thread(() -> {
                int done = 0;
                try {
                    while (true) {
                        String ticket = rail.take();           // waits while the rail is empty
                        if (ticket == PILL) break;             // this cook stops; the others go on
                        done++;
                        cooked.incrementAndGet();
                    }
                    System.out.println(Thread.currentThread().getName() + " got its pill after " + done + " orders");
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "cook-" + c);
            t.setDaemon(true);
            t.start();
            cooks.add(t);
        }
        List<Thread> waiters = new ArrayList<>();
        for (int p = 0; p < 2; p++) {
            int me = p;
            Thread t = new Thread(() -> {
                try {
                    for (int i = 0; i < 1_000; i++) rail.put("order-" + me + "-" + i);   // waits while the rail is full
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "waiter-" + p);
            t.setDaemon(true);
            t.start();
            waiters.add(t);
        }
        if (mode.equals("early")) {
            for (int c = 0; c < cooks.size(); c++) rail.put(PILL);          // too early: the waiters still work
            for (Thread t : waiters) t.join(1_000);
        } else {
            for (Thread t : waiters) t.join();                              // 1. each waiter ended...
            int pills = mode.equals("onepill") ? 1 : cooks.size();
            for (int c = 0; c < pills; c++) rail.put(PILL);                 // 2. ...then the pills
        }
        for (Thread t : cooks) t.join(1_000);
        System.out.printf("orders cooked: %,d of 2,000%n", cooked.get());
        System.out.println("cooks still waiting: " + waiting(cooks, "take"));
        System.out.println("waiters still waiting: " + waiting(waiters, "put"));
    }

    static String waiting(List<Thread> threads, String call) {
        List<Thread> alive = threads.stream().filter(Thread::isAlive).toList();
        return alive.size() + (alive.isEmpty() ? "" : " (" + alive.get(0).getState() + " in " + call + ")");
    }
}

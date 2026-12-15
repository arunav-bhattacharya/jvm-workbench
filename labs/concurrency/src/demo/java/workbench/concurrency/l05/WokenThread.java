package workbench.concurrency.l05;

import java.util.ArrayDeque;
import java.util.Deque;

/** One cook waits for an order. A waiter adds it, calls notifyAll(), and keeps the lock for 500 ms more. */
public class WokenThread {
    static final Object lock = new Object();
    static final Deque<String> rail = new ArrayDeque<>();
    static final long t0 = System.nanoTime();

    public static void main(String[] args) throws InterruptedException {
        Thread cook = new Thread(() -> {
            synchronized (lock) {
                try {
                    while (rail.isEmpty()) lock.wait();     // gives the lock back while it waits
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    return;
                }
                say("cook took " + rail.removeFirst());
            }
        }, "cook");
        cook.start();
        while (cook.getState() != Thread.State.WAITING) Thread.sleep(10);
        say("cook in wait():          " + cook.getState());

        Thread waiter = new Thread(() -> {
            synchronized (lock) {                           // the cook is in a block on lock, and the waiter gets in
                rail.addLast("order-1");
                lock.notifyAll();
                say("waiter called notifyAll()");
                pause(500);                                 // the waiter keeps the lock for 500 ms more
                say("waiter leaves the block");
            }
        }, "waiter");
        waiter.start();
        Thread.sleep(250);                                  // the middle of the 500 ms
        say("cook after notifyAll():  " + cook.getState());
        cook.join();
        waiter.join();
    }

    static void say(String s) {
        System.out.printf("%4d ms: %s%n", (System.nanoTime() - t0) / 1_000_000, s);
    }

    static void pause(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}

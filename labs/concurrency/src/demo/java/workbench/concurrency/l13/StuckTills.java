package workbench.concurrency.l13;

import java.util.concurrent.locks.ReentrantLock;

/**
 * A program to take thread dumps of. till-0 takes a ReentrantLock and makes a slow call with the lock in its hand.
 * till-1, till-2 and till-3 wait for that lock. clerk-0 holds a monitor, and clerk-1 waits for it.
 * idle-0 is in Object.wait(), and busy-0 counts in a loop. The program prints its PID and stays alive
 * for 60 seconds (or for the number of seconds in -Pargs).
 */
public class StuckTills {
    static final ReentrantLock drawer = new ReentrantLock();
    static final Object printer = new Object();
    static final Object bell = new Object();
    static volatile boolean open = true;

    static void slowCall(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    public static void main(String[] args) throws InterruptedException {
        long ms = (args.length > 0 ? Long.parseLong(args[0]) : 60) * 1_000;
        Thread first = new Thread(() -> {
            drawer.lock();
            try { slowCall(ms); } finally { drawer.unlock(); }      // a slow call with the lock in its hand
        }, "till-0");
        first.start();
        Thread.sleep(200);
        for (int i = 1; i <= 3; i++) {
            new Thread(() -> {
                drawer.lock();                                      // waits for till-0
                try { slowCall(1); } finally { drawer.unlock(); }
            }, "till-" + i).start();
        }
        new Thread(() -> { synchronized (printer) { slowCall(ms); } }, "clerk-0").start();
        Thread.sleep(200);
        new Thread(() -> { synchronized (printer) { slowCall(1); } }, "clerk-1").start();
        Thread idle = new Thread(() -> {
            synchronized (bell) {
                try { while (open) bell.wait(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            }
        }, "idle-0");
        idle.start();
        Thread busy = new Thread(() -> { long n = 0; while (open) n++; }, "busy-0");
        busy.start();

        long pid = ProcessHandle.current().pid();
        System.out.println("PID " + pid + ". In a second terminal, run: jcmd " + pid + " Thread.print -l");
        System.out.println("The program ends after " + ms / 1_000 + " seconds.");
        first.join();
        open = false;
        synchronized (bell) { bell.notifyAll(); }
        System.out.println("till-0 gave the lock back.");
    }
}

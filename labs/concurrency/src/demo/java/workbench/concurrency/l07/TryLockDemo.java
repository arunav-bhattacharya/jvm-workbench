package workbench.concurrency.l07;

import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;

/**
 * The end-of-day interest job holds the ledger lock for 1.5 s.
 * Three threads want in, each in a different way. Each line starts with the time since they started.
 * -Pargs=2000 lets the cash machine wait 2,000 ms in place of 200 ms.
 */
public class TryLockDemo {
    static final ReentrantLock ledger = new ReentrantLock();
    static final Object monitor = new Object();          // older code still guards the ledger with this
    static long start;

    public static void main(String[] args) throws InterruptedException {
        long limit = args.length > 0 ? Long.parseLong(args[0]) : 200;
        Thread interest = new Thread(() -> {
            ledger.lock();
            try {
                synchronized (monitor) {                  // the job holds the lock AND the monitor
                    pause(1_500);                         // adding interest to every account
                }
            } finally {
                ledger.unlock();
            }
        }, "interest");
        interest.start();
        Thread.sleep(100);                                // let the interest job get in first

        Thread cashMachine = new Thread(() -> {
            try {
                if (ledger.tryLock(limit, TimeUnit.MILLISECONDS)) {    // wait at most `limit` ms
                    try { say("cash-machine: got the lock"); } finally { ledger.unlock(); }
                } else {
                    say("cash-machine: no lock, asks the customer to try again");
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, "cash-machine");

        Thread statement = new Thread(() -> {
            try {
                ledger.lockInterruptibly();                            // an interrupt can cancel this wait
                try { say("statement: got the lock"); } finally { ledger.unlock(); }
            } catch (InterruptedException e) {
                say("statement: interrupted while it waited, and stops");
            }
        }, "statement");

        Thread teller = new Thread(() -> {
            synchronized (monitor) {                                   // no way to give up here
                say("teller: got the monitor, interrupted=" + Thread.currentThread().isInterrupted());
            }
        }, "teller");

        start = System.nanoTime();
        cashMachine.start();
        statement.start();
        teller.start();
        Thread.sleep(400);
        say("main: statement is " + statement.getState() + ", teller is " + teller.getState() + "; main interrupts the two");
        statement.interrupt();                            // the program is shutting down
        teller.interrupt();
        for (Thread t : new Thread[] {cashMachine, statement, teller, interest}) t.join();
    }

    static void say(String line) {
        System.out.printf("%5d ms  %s%n", (System.nanoTime() - start) / 1_000_000, line);
    }

    static void pause(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}

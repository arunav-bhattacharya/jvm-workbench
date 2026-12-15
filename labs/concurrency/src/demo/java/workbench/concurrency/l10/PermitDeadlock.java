package workbench.concurrency.l10;

import java.lang.management.ManagementFactory;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Semaphore;

/**
 * Two threads each hold one permit of a Semaphore of 2, and each thread waits for a second permit.
 * No thread can go on. The demo asks the deadlock detector of the JVM, and prints the states.
 * With -Pargs=30 the demo stays alive for 30 seconds, so that you can run jcmd <pid> Thread.print.
 */
public class PermitDeadlock {
    public static void main(String[] args) throws InterruptedException {
        Semaphore bank = new Semaphore(2);
        CountDownLatch bothHold = new CountDownLatch(2);
        Thread[] calls = new Thread[2];
        for (int i = 0; i < 2; i++) {
            calls[i] = new Thread(() -> {
                try {
                    bank.acquire();                                    // the first permit
                    bothHold.countDown();
                    bothHold.await();                                  // now each thread holds one permit
                    bank.acquire();                                    // the second permit: no permit is left
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }, "call-" + i);
            calls[i].setDaemon(true);
            calls[i].start();
        }
        Thread.sleep(500);
        for (Thread t : calls) {
            String where = "";
            for (StackTraceElement f : t.getStackTrace()) {
                if (f.getClassName().endsWith(".Semaphore")) where = "Semaphore." + f.getMethodName() + "()";
            }
            System.out.println(t.getName() + ": " + t.getState() + " in " + where);
        }
        System.out.println("permits: " + bank.availablePermits() + ", threads in the queue: " + bank.getQueueLength());
        long[] found = ManagementFactory.getThreadMXBean().findDeadlockedThreads();
        System.out.println("findDeadlockedThreads(): " + (found == null ? "null (no deadlock found)" : found.length + " threads"));
        if (args.length > 0) {
            System.out.println("pid " + ProcessHandle.current().pid() + ", alive for " + args[0] + " s");
            Thread.sleep(Long.parseLong(args[0]) * 1_000);
        }
    }
}

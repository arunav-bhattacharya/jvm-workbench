package workbench.concurrency.l05;

/** The dish is ready before the waiter starts to wait. With the argument "state", the waiter waits for a field. */
public class SignalFirst {
    static final Object lock = new Object();
    static boolean dishReady;                               // guarded by lock

    public static void main(String[] args) throws InterruptedException {
        boolean useState = args.length > 0 && args[0].equals("state");
        synchronized (lock) {                               // the kitchen: the dish is ready, and no thread waits
            dishReady = true;
            lock.notifyAll();
        }
        long t0 = System.nanoTime();
        Thread waiter = new Thread(() -> {
            synchronized (lock) {
                try {
                    if (useState) {
                        while (!dishReady) lock.wait();     // waits for a state
                    } else {
                        lock.wait();                        // waits for a signal, and the signal came before
                    }
                } catch (InterruptedException e) {
                    System.out.println("waiter: interrupted in wait()");
                    return;
                }
                System.out.println("waiter: the dish is ready");
            }
        }, "waiter");
        waiter.start();
        waiter.join(2_000);
        System.out.printf("after %,d ms the waiter thread is %s%n",
                (System.nanoTime() - t0) / 1_000_000, waiter.getState());
        waiter.interrupt();                                 // so that the demo ends
        waiter.join();
    }
}

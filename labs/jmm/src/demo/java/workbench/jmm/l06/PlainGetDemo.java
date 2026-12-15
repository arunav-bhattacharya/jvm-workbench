package workbench.jmm.l06;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;

/**
 * A worker loops until the shop is closed. The field closed is volatile, and main writes it after one second.
 * The argument picks the read of the loop: plain (VarHandle.get, the default), opaque (VarHandle.getOpaque)
 * or field (an ordinary read of the volatile field).
 */
public class PlainGetDemo {
    static final class Shop { volatile boolean closed; }

    static final VarHandle CLOSED;
    static {
        try {
            CLOSED = MethodHandles.lookup().findVarHandle(Shop.class, "closed", boolean.class);
        } catch (ReflectiveOperationException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    public static void main(String[] args) throws InterruptedException {
        String mode = args.length > 0 ? args[0] : "plain";
        Shop shop = new Shop();
        Thread worker = new Thread(() -> {
            long spins = 0;
            switch (mode) {
                case "field" -> { while (!shop.closed) spins++; }                              // a volatile read
                case "opaque" -> { while (!(boolean) CLOSED.getOpaque(shop)) spins++; }        // an opaque read
                default -> { while (!(boolean) CLOSED.get(shop)) spins++; }                    // a plain read
            }
            System.out.printf("%s: the worker saw the write after %,d spins%n", mode, spins);
        }, "worker");
        worker.setDaemon(true);   // the JVM can exit when the worker still loops
        worker.start();

        Thread.sleep(1000);
        shop.closed = true;       // a volatile write
        worker.join(3000);
        System.out.printf("%s: worker still in its loop 3 s after the write? %b%n", mode, worker.isAlive());
    }
}

// Java equivalent of BlockingDoor.kt, from the Java side: plain Java that calls the two doors of the
// Kotlin RoastKitchen. The file has no Continuation and no coroutine.
package workbench.coroutines.l11;

import java.util.concurrent.CompletableFuture;

public class BlockingDoorJava {
    interface Call { String run() throws Exception; }

    /** Runs the call on a new thread, and interrupts that thread after 100 ms. */
    static void interruptAfter100Ms(String label, Call call) throws InterruptedException {
        long t0 = System.nanoTime();
        Thread caller = new Thread(() -> {
            String end;
            try { end = call.run(); } catch (Exception e) { end = e.getClass().getSimpleName(); }
            System.out.println("  " + label + " ended with " + end + " after " + (System.nanoTime() - t0) / 1_000_000 + " ms");
        });
        caller.start();
        Thread.sleep(100);
        caller.interrupt();
        caller.join();
    }

    public static void main(String[] args) throws Exception {
        try (RoastKitchen kitchen = new RoastKitchen()) {
            System.out.println("1. the blocking door is one line of Java:");
            long t0 = System.nanoTime();
            String soup = kitchen.cookBlocking("soup");
            System.out.println("  " + soup + " after " + (System.nanoTime() - t0) / 1_000_000 + " ms");

            System.out.println("2. an interrupt of a caller at the blocking door:");
            interruptAfter100Ms("cookBlocking()", () -> kitchen.cookBlocking("roast"));

            System.out.println("3. an interrupt of a caller at get() of the future door:");
            CompletableFuture<String> future = kitchen.cookAsync("pie");
            interruptAfter100Ms("get()", future::get);
            System.out.println("  the future gave later: " + future.get());

            System.out.println("4. the limit of the blocking door:");
            long t1 = System.nanoTime();
            try {
                kitchen.cookBlocking("stew", 300);
            } catch (Exception e) {
                System.out.println("  " + e.getClass().getSimpleName() + " after " + (System.nanoTime() - t1) / 1_000_000 + " ms");
            }
        }
    }
}

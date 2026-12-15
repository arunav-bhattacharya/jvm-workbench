package workbench.patterns.l11;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

/** Guarded suspension: the counter waits until the courier confirms a pickup, or stops after a time limit. */
public class PickupDemo {
    static final class Confirmations {
        private final ConcurrentHashMap<String, CompletableFuture<String>> pending = new ConcurrentHashMap<>();

        private CompletableFuture<String> slot(String orderNo) {
            return pending.computeIfAbsent(orderNo, no -> new CompletableFuture<>());
        }

        String await(String orderNo, long millis) throws Exception {
            try {
                return slot(orderNo).get(millis, TimeUnit.MILLISECONDS);     // this thread waits here
            } finally {
                pending.remove(orderNo);
            }
        }

        void confirm(String orderNo, String courier) { slot(orderNo).complete(courier); }   // also good before the wait
    }

    public static void main(String[] args) throws Exception {
        Confirmations confirmations = new Confirmations();
        Thread courier = Thread.ofVirtual().start(() -> {
            try { Thread.sleep(50); } catch (InterruptedException e) { return; }
            confirmations.confirm("7781", "Pedal Post");
        });
        System.out.println("7781: " + confirmations.await("7781", 1_000));
        courier.join();

        confirmations.confirm("7782", "Big Blue Vans");                      // the answer comes first
        System.out.println("7782: " + confirmations.await("7782", 1_000));

        try {
            confirmations.await("7783", 100);                                // nobody confirms
        } catch (TimeoutException e) {
            System.out.println("7783: no answer in 100 ms");
        }
    }
}

package workbench.patterns.l01;

import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

/** The worked example: a charge for each district, with the zones passed in and loaded at the first use. */
public class DeliveryChargeDemo {
    interface Zones { long centsFor(String district); }

    static final class DeliveryCharge {
        private final Zones zones;
        DeliveryCharge(Zones zones) { this.zones = zones; }
        long chargeCents(String district, int parcels) { return zones.centsFor(district) * parcels; }
    }

    static final class FileZones implements Zones {
        private final Supplier<Map<String, Long>> file;
        private final Object lock = new Object();
        private volatile Map<String, Long> table;              // volatile: a reader sees the full map

        FileZones(Supplier<Map<String, Long>> file) { this.file = file; }

        @Override public long centsFor(String district) {
            Map<String, Long> t = table;                       // fast path: one read, no lock
            if (t == null) {
                synchronized (lock) {
                    t = table;                                 // the second check, under the lock
                    if (t == null) table = t = file.get();
                }
            }
            return t.getOrDefault(district, 400L);
        }
    }

    public static void main(String[] args) throws InterruptedException {
        System.out.println("test with 300 cents: " + new DeliveryCharge(d -> 300).chargeCents("HARBOUR", 2));

        AtomicInteger reads = new AtomicInteger();
        DeliveryCharge charge = new DeliveryCharge(new FileZones(() -> {   // main makes one, and passes it in
            reads.incrementAndGet();
            try { Thread.sleep(20); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            return Map.of("HARBOUR", 300L, "OLD TOWN", 250L);
        }));
        CountDownLatch go = new CountDownLatch(1);
        Thread[] orders = new Thread[8];
        for (int i = 0; i < orders.length; i++) {
            orders[i] = new Thread(() -> {
                try { go.await(); } catch (InterruptedException e) { return; }
                charge.chargeCents("OLD TOWN", 3);
            });
            orders[i].start();
        }
        go.countDown();
        for (Thread t : orders) t.join();
        System.out.println("OLD TOWN, 3 parcels: " + charge.chargeCents("OLD TOWN", 3));
        System.out.println("HILLTOP, 1 parcel:   " + charge.chargeCents("HILLTOP", 1));
        System.out.println("8 orders together, the zones file was read " + reads.get() + " time(s)");
    }
}

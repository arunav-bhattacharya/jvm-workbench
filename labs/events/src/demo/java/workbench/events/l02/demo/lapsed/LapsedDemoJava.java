package workbench.events.l02.demo.lapsed;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

public class LapsedDemoJava {
    record ParcelCollected(String parcelId, long grams) {}

    interface Subscription extends AutoCloseable {
        @Override void close();                           // no checked exception
    }

    static final class Bus {
        private final List<Consumer<ParcelCollected>> handlers = new CopyOnWriteArrayList<>();

        /** The handle: close() removes this handler. */
        Subscription subscribe(Consumer<ParcelCollected> handler) {
            handlers.add(handler);
            return () -> handlers.remove(handler);
        }

        int publish(ParcelCollected event) {
            int called = 0;
            for (Consumer<ParcelCollected> h : handlers) { h.accept(event); called++; }
            return called;
        }
    }

    /** The screen of one rider. It wants to hear each event while the rider is logged in. */
    static final class RiderScreen implements AutoCloseable {
        int lines = 0;
        private final Subscription subscription;
        RiderScreen(Bus bus) { subscription = bus.subscribe(e -> lines++); }
        @Override public void close() { subscription.close(); }
    }

    /** 1,000 riders log in and out. How many handlers does one event call after that? */
    public static void main(String[] args) {
        for (boolean close : new boolean[] {false, true}) {
            Bus bus = new Bus();
            for (int i = 0; i < 1_000; i++) {
                RiderScreen screen = new RiderScreen(bus);     // log in
                if (close) screen.close();                     // log out
            }
            try (RiderScreen now = new RiderScreen(bus)) {     // one rider is logged in now
                System.out.printf("%-22s one event calls %,5d handlers%n",
                        close ? "each screen closed:" : "no screen closed:", bus.publish(new ParcelCollected("PP-7781", 2_500)));
            }
        }
    }
}

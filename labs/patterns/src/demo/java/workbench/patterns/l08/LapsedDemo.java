package workbench.patterns.l08;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/** A listener that nobody removes: it keeps its owner in memory, and it runs for each order. */
public class LapsedDemo {
    static final class Bus {
        private final List<Consumer<String>> listeners = new CopyOnWriteArrayList<>();

        AutoCloseable subscribe(Consumer<String> listener) {
            listeners.add(listener);
            return () -> listeners.remove(listener);
        }
        void publish(String event) {
            for (Consumer<String> l : listeners) l.accept(event);
        }
    }

    static int calls;

    /** One visit to the website. Its listener uses a field, so the bus keeps the full object. */
    static final class Visit implements AutoCloseable {
        private final byte[] page = new byte[100_000];
        private final AutoCloseable handle;
        Visit(Bus bus) { handle = bus.subscribe(item -> { calls++; page[0]++; }); }
        @Override public void close() throws Exception { handle.close(); }
    }

    static void day(String name, boolean close) throws Exception {
        Bus bus = new Bus();
        long before = usedMb();
        for (int i = 0; i < 1_000; i++) {
            Visit visit = new Visit(bus);
            if (close) visit.close();                             // the visit ends, and its listener leaves
        }
        calls = 0;
        bus.publish("rye bread");
        System.out.println(name + ": one order makes " + calls + " calls, and the visits hold " + (usedMb() - before) + " MB");
        bus.publish("jam");                                       // the bus is still in use here
    }

    static long usedMb() {
        System.gc();
        Runtime rt = Runtime.getRuntime();
        return (rt.totalMemory() - rt.freeMemory()) / 1_000_000;
    }

    public static void main(String[] args) throws Exception {
        day("nobody leaves", false);
        day("each one leaves", true);

        // a listener that wants only one order, and leaves while the bus calls it
        Bus bus = new Bus();
        AutoCloseable[] handle = new AutoCloseable[1];
        handle[0] = bus.subscribe(item -> {
            System.out.println("first rye bread for Ana: " + item);
            try { handle[0].close(); } catch (Exception e) { throw new IllegalStateException(e); }
        });
        bus.subscribe(item -> System.out.println("stock view: " + item));
        bus.subscribe(item -> System.out.println("email: " + item));
        bus.publish("rye bread");
        bus.publish("jam");
    }
}

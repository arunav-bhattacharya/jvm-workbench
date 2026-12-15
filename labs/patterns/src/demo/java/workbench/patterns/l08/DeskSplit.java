package workbench.patterns.l08;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;

/** The order desk: first one method that calls everybody, and then an order, a bus and a stored slip. */
public class DeskSplit {
    record Order(int no, String customer, String item) {}
    record Slip(String command, int order) {}

    static final List<String> book = new ArrayList<>(), bakery = new ArrayList<>();
    static final List<Slip> slips = new ArrayList<>();            // a table in the database of the shop

    static void chart(Order o) { throw new IllegalStateException("the sales chart is down"); }

    // the old desk: each part of the shop is called by name
    static void placeOld(Order o) {
        book.add(o.customer() + ": " + o.item());
        chart(o);
        bakery.add(o.item());
    }

    static final class Bus {
        private final List<Consumer<Order>> listeners = new CopyOnWriteArrayList<>();
        void subscribe(Consumer<Order> l) { listeners.add(l); }
        void publish(Order o) {
            for (Consumer<Order> l : listeners) {
                try {
                    l.accept(o);
                } catch (RuntimeException e) {
                    System.out.println("  (a listener failed: " + e.getMessage() + ")");
                }
            }
        }
    }

    static final Bus bus = new Bus();

    // the new desk: the order and the slip for the bakery are saved together, and the bus tells the others
    static void placeNew(Order o) {
        book.add(o.customer() + ": " + o.item());                 // in a real shop: these two lines in one transaction
        slips.add(new Slip("bake " + o.item(), o.no()));
        bus.publish(o);                                           // listeners: the shop can lose these
    }

    public static void main(String[] args) {
        try {
            placeOld(new Order(7781, "Ana", "rye bread"));
        } catch (IllegalStateException e) {
            System.out.println("old desk: " + e.getMessage());
        }
        System.out.println("  book " + book + ", bakery " + bakery);

        book.clear();
        bus.subscribe(DeskSplit::chart);
        bus.subscribe(o -> System.out.println("  stock view: one " + o.item() + " less"));
        System.out.println("new desk:");
        placeNew(new Order(7781, "Ana", "rye bread"));
        System.out.println("  book " + book + ", slips " + slips);
    }
}

package workbench.patterns.l04;

import java.util.concurrent.TimeoutException;

/** One desk and three warehouses: the old program, a new one, and a lambda for a test. The desk is the same each time. */
public class PortsDemo {

    // the port: the words of the shop
    interface Store { Answer reserve(String product, int kilos); }
    sealed interface Answer {
        record Held(String id) implements Answer {}
        record NoStock() implements Answer {}
        record Closed() implements Answer {}
    }

    // the desk knows only the port
    record Desk(Store store) {
        String order(String product, int kilos) {
            return switch (store.reserve(product, kilos)) {           // no default: each answer has a line
                case Answer.Held held -> "placed, hold " + held.id();
                case Answer.NoStock none -> "refused, no stock";
                case Answer.Closed closed -> "try again later";
            };
        }
    }

    // two programs that we cannot change. Each has its own words, codes and exceptions.
    static final class OldProgram {
        String hold(String item, String weight) { return Integer.parseInt(weight) <= 50 ? "00|H" + item : "51|"; }
    }
    static final class NewProgram {
        long book(int item, long grams) throws TimeoutException {
            if (item == 5150) throw new TimeoutException("no answer in 120 ms");
            return grams <= 50_000 ? 9_000 + item : -1;
        }
    }

    static int itemNumber(String product) { return product.equals("TEA") ? 5150 : 4711; }

    // one adapter for each program. The codes 00, 51 and -1 are only here.
    record OldStore(OldProgram old) implements Store {
        public Answer reserve(String product, int kilos) {
            String[] parts = old.hold("" + itemNumber(product), "" + kilos).split("\\|", -1);
            return parts[0].equals("00") ? new Answer.Held(parts[1]) : new Answer.NoStock();
        }
    }
    record NewStore(NewProgram program) implements Store {
        public Answer reserve(String product, int kilos) {
            try {
                long id = program.book(itemNumber(product), kilos * 1_000L);
                return id < 0 ? new Answer.NoStock() : new Answer.Held("N" + id);
            } catch (TimeoutException e) {
                return new Answer.Closed();
            }
        }
    }

    static void show(String name, Store store) {
        Desk desk = new Desk(store);
        System.out.println(name + " 2 kg flour: " + desk.order("FLOUR", 2));
        System.out.println(name + " 60 kg flour: " + desk.order("FLOUR", 60));
        System.out.println(name + " 1 kg tea: " + desk.order("TEA", 1));
    }

    public static void main(String[] args) {
        show("old program,", new OldStore(new OldProgram()));
        show("new program,", new NewStore(new NewProgram()));
        System.out.println("a test,      1 kg tea: " + new Desk((product, kilos) -> new Answer.Held("TEST")).order("TEA", 1));
    }
}

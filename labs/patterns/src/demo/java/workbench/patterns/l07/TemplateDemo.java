package workbench.patterns.l07;

import java.util.AbstractList;
import java.util.List;

/** Template Method: the base class has the steps, and a subclass fills the blank. The JDK does it in AbstractList. */
public class TemplateDemo {
    abstract static class CourierCall<T> {
        public final T execute() {                        // the steps: no subclass can change them
            System.out.println("  start " + name());
            try {
                return doCall();                          // the blank
            } finally {
                System.out.println("  end   " + name());
            }
        }
        protected abstract String name();                 // hook 1
        protected abstract T doCall();                    // hook 2
    }

    static final class Book extends CourierCall<String> {
        protected String name() { return "book"; }
        protected String doCall() { return "PP-1250"; }
    }

    static final class Cancel extends CourierCall<String> {
        protected String name() { return "cancel"; }
        protected String doCall() { throw new IllegalStateException("line busy"); }
    }

    /** Two hooks, and AbstractList gives the other methods of List. */
    static final class Couriers extends AbstractList<String> {
        private final String[] names = {"Pedal Post", "Big Blue Vans", "Kestrel"};
        @Override public String get(int i) { return names[i]; }
        @Override public int size() { return names.length; }
    }

    public static void main(String[] args) {
        System.out.println("result: " + new Book().execute());
        try {
            new Cancel().execute();
        } catch (IllegalStateException e) {
            System.out.println("error:  " + e.getMessage());
        }
        List<String> couriers = new Couriers();
        System.out.println(couriers + "  Kestrel at " + couriers.indexOf("Kestrel") + "  reversed " + couriers.reversed());
    }
}

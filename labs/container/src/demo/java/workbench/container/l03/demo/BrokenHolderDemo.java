package workbench.container.l03.demo;

import workbench.container.l03.SingletonCell;

import java.util.function.Supplier;

/** A constructor fails one time, and then the cause is repaired. Which container works again without a restart? */
public class BrokenHolderDemo {
    static String address;                                                // the missing setting

    static class BookingLink {
        BookingLink() {
            if (address == null) throw new IllegalStateException("no address");
        }
    }

    static final class BookingLink_Holder {
        static final BookingLink INSTANCE = new BookingLink();
    }

    public static void main(String[] args) {
        SingletonCell<BookingLink> cell = new SingletonCell<>(BookingLink::new);
        System.out.println("no address:");
        report("cell  ", cell::get);
        report("holder", () -> BookingLink_Holder.INSTANCE);
        address = "https://booking.example/v2";
        System.out.println("with an address:");
        report("cell  ", cell::get);
        report("holder", () -> BookingLink_Holder.INSTANCE);
    }

    static void report(String name, Supplier<Object> get) {
        try {
            get.get();
            System.out.println("  " + name + " works");
        } catch (Throwable t) {                                           // an Error too, for this demo only
            System.out.println("  " + name + " " + t.getClass().getSimpleName() + ": " + t.getMessage());
        }
    }
}

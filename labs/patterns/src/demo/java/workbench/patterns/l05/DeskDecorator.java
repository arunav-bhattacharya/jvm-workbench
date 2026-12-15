package workbench.patterns.l05;

/** A decorator for an interface with three methods. Only one method changes, and Java needs all three. */
public class DeskDecorator {

    interface CourierDesk {
        String book(int grams);
        String track(String ref);
        String cancel(String ref);
    }

    static final class CountingDesk implements CourierDesk {
        private final CourierDesk inner;
        int bookings;
        CountingDesk(CourierDesk inner) { this.inner = inner; }
        public String book(int grams) { bookings++; return inner.book(grams); }
        public String track(String ref) { return inner.track(ref); }       // only passes the call on
        public String cancel(String ref) { return inner.cancel(ref); }     // only passes the call on
    }

    static final class PedalPost implements CourierDesk {
        public String book(int grams) { return "PP-" + grams; }
        public String track(String ref) { return ref + " is on its way"; }
        public String cancel(String ref) { return ref + " is canceled"; }
    }

    public static void main(String[] args) {
        CountingDesk desk = new CountingDesk(new PedalPost());
        String ref = desk.book(1_250);
        System.out.println(desk.track(ref));
        System.out.println(desk.cancel(ref));
        System.out.println("bookings: " + desk.bookings);
    }
}

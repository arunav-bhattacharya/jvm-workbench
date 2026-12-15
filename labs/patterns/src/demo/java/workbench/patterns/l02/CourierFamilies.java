package workbench.patterns.l02;

/** Abstract Factory: one choice gives a booker and a tracker of the same courier company. */
public class CourierFamilies {
    enum Courier { BIKE, VAN }
    interface Booker { String book(String orderId, int grams); }
    interface Tracker { String track(String reference); }

    // the abstract factory: it makes each product of one family
    interface CourierServices {
        Booker booker();
        Tracker tracker();

        static CourierServices forCourier(Courier courier) {
            return switch (courier) {                       // no default
                case BIKE -> new CompanyServices("Pedal Post", "PP");
                case VAN -> new CompanyServices("Big Blue Vans", "BB");
            };
        }
    }

    // one family is one set of settings, so its two products always match
    record CompanyServices(String company, String prefix) implements CourierServices {
        public Booker booker() { return (orderId, grams) -> prefix + "-" + orderId + "-" + grams; }
        public Tracker tracker() {
            return reference -> {
                if (!reference.startsWith(prefix + "-")) throw new IllegalArgumentException(reference + " is not from " + company);
                return company + ": " + reference + " is on its way";
            };
        }
    }

    // a family for tests
    record FakeServices() implements CourierServices {
        public Booker booker() { return (orderId, grams) -> "FAKE-" + orderId; }
        public Tracker tracker() { return reference -> "fake: " + reference; }
    }

    public static void main(String[] args) {
        // Each part of the program picks its own product: nothing stops a wrong pair
        CourierServices bike = CourierServices.forCourier(Courier.BIKE), van = CourierServices.forCourier(Courier.VAN);
        pair(bike.booker(), van.tracker());
        pair(van.booker(), bike.tracker());

        // One choice for the two products
        for (Courier courier : Courier.values()) {
            ship(courier + " family", CourierServices.forCourier(courier));
        }
        ship("test family", new FakeServices());
    }

    static void pair(Booker booker, Tracker tracker) {
        try {
            System.out.println("pair: " + tracker.track(booker.book("o-17", 2_500)));
        } catch (IllegalArgumentException e) {
            System.out.println("wrong pair: " + e.getMessage());
        }
    }

    static void ship(String name, CourierServices services) {   // knows only the interface
        String reference = services.booker().book("o-17", 2_500);
        System.out.println(name + ": " + services.tracker().track(reference));
    }
}

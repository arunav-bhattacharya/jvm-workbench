package workbench.patterns.l02;

/** The worked example: four constructors that look the same, and then factories with names. */
public class DeliveryFactories {
    // Before: the types of the parameters decide what you get
    static final class OldDelivery {
        final String kind, note;
        OldDelivery(String orderId, int grams) { this(orderId, grams, ""); }
        OldDelivery(String orderId) { this(orderId, ""); }
        OldDelivery(String orderId, int grams, String note) { kind = "to the door"; this.note = note; }
        OldDelivery(String orderId, String note) { kind = "collect in the shop"; this.note = note; }
        @Override public String toString() { return kind + ", note '" + note + "'"; }
    }

    // After: the name says what you get, and the factory picks the record
    sealed interface Delivery permits Collect, ToDoor {
        String orderId();

        static Delivery collect(String orderId, String note) { return new Collect(orderId, note); }
        static Delivery toDoor(String orderId, int grams, String note) { return new ToDoor(orderId, grams, note); }
    }

    record Collect(String orderId, String note) implements Delivery {}

    record ToDoor(String orderId, int grams, String note) implements Delivery {
        ToDoor {                                                    // the rule is in the record, so nobody goes around it
            if (grams <= 0) throw new IllegalArgumentException("a parcel needs a weight");
        }
    }

    static String plan(Delivery delivery) {
        return switch (delivery) {                                  // no default
            case Collect c -> "shelf behind the till: " + c.orderId();
            case ToDoor d -> d.grams() > 5_000 ? "van: " + d.orderId() : "bike: " + d.orderId();
        };
    }

    public static void main(String[] args) {
        System.out.println("new OldDelivery(\"o-1\", \"after 5pm\") -> " + new OldDelivery("o-1", "after 5pm"));
        System.out.println(Delivery.collect("o-1", "after 5pm"));
        System.out.println(plan(Delivery.collect("o-1", "after 5pm")));
        System.out.println(plan(Delivery.toDoor("o-2", 12_000, "blue gate")));
        try {
            Delivery.toDoor("o-3", 0, "");
        } catch (IllegalArgumentException e) {
            System.out.println("toDoor with 0 g: " + e.getMessage());
        }
    }
}

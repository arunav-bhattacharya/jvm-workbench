package workbench.generics.l10.demo;

/** The Java twin of PickupDemo.kt. */
public class PickupDemoJava {

    // The first draft is a copy of GiftBoxBuilder. Remove the slashes, predict the error, and run.
    // static class DraftPickup extends SelfTypeDemoJava.Builder<SelfTypeDemoJava.GiftBoxBuilder> { @Override protected SelfTypeDemoJava.GiftBoxBuilder self() { return this; } }

    /** B is PickupBuilder, so the setters of the base class return a PickupBuilder. */
    static final class PickupBuilder extends SelfTypeDemoJava.Builder<PickupBuilder> {
        private String time;
        PickupBuilder pickupAt(String time) { this.time = time; return this; }
        @Override protected PickupBuilder self() { return this; }
        Pickup build() {
            if (time == null) throw new IllegalStateException("a pickup time is required");
            return new Pickup(grams, time);
        }
    }

    public static void main(String[] args) {
        System.out.println(new PickupBuilder().grams(2_500).pickupAt("17:30").build());
        try {
            new PickupBuilder().grams(2_500).build();
        } catch (IllegalStateException e) {
            System.out.println("IllegalStateException: " + e.getMessage());
        }
    }
}

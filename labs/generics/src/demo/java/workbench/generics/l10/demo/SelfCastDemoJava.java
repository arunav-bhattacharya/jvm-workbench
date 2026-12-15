package workbench.generics.l10.demo;

/** The Java twin of SelfCastDemo.kt. */
public class SelfCastDemoJava {

    /** The short form: a cast in the base class, and no self() in the subclass. The compiler cannot check this cast. */
    static abstract class CastBuilder<B extends CastBuilder<B>> {
        protected int grams;
        @SuppressWarnings("unchecked")
        B grams(int grams) { this.grams = grams; return (B) this; }
    }
    static final class CastGiftBox extends CastBuilder<CastGiftBox> {
        String ribbon(String colour) { return "gift box, " + grams + " g, " + colour + " ribbon"; }
    }
    static final class CastPickup extends CastBuilder<CastGiftBox> {}      // a copy, and the name in B is still the old one

    /** A wrong name in B also compiles with self(), but only with an object of the other class. */
    static final class Liar extends SelfTypeDemoJava.Builder<SelfTypeDemoJava.GiftBoxBuilder> {
        @Override protected SelfTypeDemoJava.GiftBoxBuilder self() { return new SelfTypeDemoJava.GiftBoxBuilder(); }
    }

    public static void main(String[] args) {
        System.out.println(new CastGiftBox().grams(1_200).ribbon("red"));
        try {
            System.out.println(new CastPickup().grams(500).ribbon("red"));
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage().split(" \\(")[0]);
        }

        Liar liar = new Liar();
        Object form = liar.grams(500);
        System.out.println("the form is a " + form.getClass().getSimpleName() + ", the same object? " + (form == liar));
    }

    // Wrong line. Remove the slashes, predict the error, and run.
    // static class WrongName extends SelfTypeDemoJava.Builder<SelfTypeDemoJava.GiftBoxBuilder> { @Override protected SelfTypeDemoJava.GiftBoxBuilder self() { return this; } }
}

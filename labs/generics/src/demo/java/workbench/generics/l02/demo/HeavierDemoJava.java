package workbench.generics.l02.demo;

/** Java twin of HeavierDemo.kt. A bound with extends lets the body use the methods of the bound. */
public class HeavierDemoJava {

    interface Fruit { String name(); int grams(); }
    record Apple(String name, int grams) implements Fruit {}
    record Lemon(String name, int grams) implements Fruit {}

    /** Has a name and a weight, and does not say that it is a Fruit. */
    record Pebble(String name, int grams) {}

    /** The bound T extends Fruit means "T is Fruit or a subtype of it", so grams() is allowed. */
    static <T extends Fruit> T heavier(T a, T b) {
        return a.grams() >= b.grams() ? a : b;
    }

    /** No type parameter: two Fruit go in, and a Fruit comes out. */
    static Fruit heavierFruit(Fruit a, Fruit b) {
        return a.grams() >= b.grams() ? a : b;
    }

    public static void main(String[] args) {
        Apple apple = heavier(new Apple("Gala", 180), new Apple("Fuji", 150));        // two apples in, an Apple out
        System.out.println("heavier: " + apple);
        Fruit fruit = heavierFruit(new Apple("Gala", 180), new Apple("Fuji", 150));   // two apples in, a Fruit out
        System.out.println("heavierFruit: " + fruit);
        System.out.println("an apple and a lemon: " + heavier(new Apple("Gala", 180), new Lemon("Eureka", 120)));

        // Wrong moves. Uncomment ONE at a time, predict the error, then run.
        // System.out.println(heavier("Gala", "Fuji"));
        // System.out.println(heavier(new Pebble("grey", 200), new Pebble("white", 90)));
        // Apple lost = heavierFruit(new Apple("Gala", 180), new Apple("Fuji", 150));
    }
}

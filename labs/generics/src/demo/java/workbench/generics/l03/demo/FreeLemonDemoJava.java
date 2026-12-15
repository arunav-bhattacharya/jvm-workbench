package workbench.generics.l03.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

/** Java twin of FreeLemonDemo.kt. Java writes the read-only view with ? extends. */
public class FreeLemonDemoJava {

    interface Fruit { String name(); }
    record Apple(String name) implements Fruit {}
    record Lemon(String name) implements Fruit {}

    /** Writes to the order: it needs a list that takes each fruit. */
    static void addFreeLemon(List<Fruit> order) { order.add(new Lemon("Eureka")); }

    /** Only reads the order: a list of some subtype of Fruit is enough. */
    static String namesOf(List<? extends Fruit> order) {
        return order.stream().map(Fruit::name).collect(Collectors.joining(", "));
    }

    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala"), new Apple("Fuji")));

        // Wrong move. Remove the two slashes, predict the error, then run.
        // addFreeLemon(apples);

        System.out.println("the crate: " + namesOf(apples));        // compiles: the function only reads

        List<Fruit> order = new ArrayList<>(apples);                 // a new list, with the label "fruit"
        addFreeLemon(order);
        System.out.println("the order: " + namesOf(order));
        System.out.println("the crate still holds " + apples.size() + " apples");
    }
}

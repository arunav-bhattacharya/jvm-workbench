package workbench.generics.l10.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * The Java twin of UnsafeVarianceDemo.kt. The contains of Java takes an Object, so the compiler accepts each argument.
 * In Java, an unchecked cast breaks a ? extends list.
 */
public class UnsafeVarianceDemoJava {

    @SuppressWarnings("unchecked")
    public static void main(String[] args) {
        List<? extends Number> weights = List.of(180, 150);
        System.out.println("contains(150): " + weights.contains(150) + ", contains(2.5): " + weights.contains(2.5));

        System.out.println("Set.of(42L).contains(42): " + Set.of(42L).contains(42));    // an Integer is not a Long
        System.out.println("contains(\"180\") compiles in Java: " + List.of(180, 150).contains("180"));

        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala", 180)));
        List<? extends Fruit> view = apples;
        ((List<Fruit>) view).add(new Lemon("Eureka", 120));    // an unchecked cast
        try {
            Apple last = apples.get(apples.size() - 1);
            System.out.println(last);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage().split(" \\(")[0]);
        }
    }
}

package workbench.generics.l03.demo;

import java.util.ArrayList;
import java.util.List;

/** Java twin of InvarianceDemo.kt. What goes wrong when a List<Apple> is used as a List<Fruit>? */
public class InvarianceDemoJava {

    interface Fruit { String name(); }
    record Apple(String name) implements Fruit {}
    record Lemon(String name) implements Fruit {}

    @SuppressWarnings("unchecked")
    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala")));

        // Step 1: remove the two slashes of the next line, and run. javac refuses it.
        // List<Fruit> view = apples;

        // Step 2: force it with a cast through a wildcard. This compiles, with an unchecked warning.
        List<Fruit> anyFruit = (List<Fruit>) (List<?>) apples;
        System.out.println("one crate, two labels: " + ((Object) anyFruit == apples));
        anyFruit.add(new Lemon("Eureka"));         // correct for a list of fruit
        System.out.println("the apple crate holds " + apples.size() + " items, and nothing failed yet");

        try {
            Apple second = apples.get(1);          // javac put a cast to Apple here
            System.out.println("second apple: " + second.name());
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage());
        }

        // The title of the lesson, with the widest types
        List<String> varieties = new ArrayList<>(List.of("Gala"));
        // List<Object> anything = varieties;
        System.out.println("varieties: " + varieties);
    }
}

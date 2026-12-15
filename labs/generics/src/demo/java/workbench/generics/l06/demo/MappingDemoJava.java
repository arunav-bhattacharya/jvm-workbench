package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.List;

/** Calls Kotlin from Java. The projections of Kotlin are wildcards here. */
public class MappingDemoJava {
    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
        List<Fruit> fruit = new ArrayList<>(List.of(new Lemon("Eureka", 120)));

        System.out.println("totalGrams from Java: " + ReadViewDemoKt.totalGrams(apples));   // List<? extends Fruit>
        WriteViewDemoKt.restock(fruit, 1);                                                 // List<? super Apple>
        System.out.println("fruit = " + fruit);

        // Wrong line. Remove the slashes, predict the error, and run.
        // WriteViewDemoKt.restock(new ArrayList<Lemon>(), 1);
    }
}

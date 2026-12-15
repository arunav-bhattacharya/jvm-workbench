package workbench.generics.l05.demo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.function.Consumer;

/** The Java twin of PecsDemo.kt. Producer extends, consumer super: the copy of the JDK has the two wildcards. */
public class PecsDemoJava {

    // the same form as java.util.Collections.copy(List<? super T> dest, List<? extends T> src)
    static <T> void copyInto(List<? extends T> from, List<? super T> to) {
        for (T x : from) to.add(x);
    }

    /** The drill: one method with each kind of parameter. */
    static void stockUp(
            List<? extends Fruit> source,           // 1: producer extends
            List<? super Fruit> bag,                // 2: consumer super
            Comparator<? super Fruit> order,        // 3: consumer super
            Consumer<? super Fruit> onArrival,      // 4: consumer super
            List<Fruit> crate) {                    // 5: gives and takes: no wildcard
        List<Fruit> sorted = new ArrayList<>(source);
        sorted.sort(order);
        for (Fruit f : sorted) {
            bag.add(f);
            onArrival.accept(f);
        }
        crate.add(crate.get(0));
    }

    public static void main(String[] args) {
        List<Apple> apples = List.of(new Apple("Gala", 180), new Apple("Fuji", 150));
        List<Fruit> shelf = new ArrayList<>(List.of(new Lemon("Eureka", 120)));
        List<Object> anything = new ArrayList<>(List.of("a paper bag"));

        copyInto(apples, shelf);
        copyInto(apples, anything);
        System.out.println("shelf = " + shelf + ", anything = " + anything);

        List<Fruit> slots = new ArrayList<>(Collections.nCopies(2, new Lemon("Eureka", 95)));
        Collections.copy(slots, apples);  // the copy of the JDK writes over the two slots
        System.out.println("slots = " + slots);

        // Wrong line. Remove the slashes, predict the error, and run.
        // copyInto(shelf, new ArrayList<Apple>());

        List<Object> bag = new ArrayList<>();
        List<Fruit> crate = new ArrayList<>(List.of(new Lemon("Eureka", 95)));
        stockUp(apples, bag, Comparator.comparingInt(Fruit::getGrams), f -> System.out.println("arrived: " + f), crate);
        System.out.println("bag = " + bag + ", crate = " + crate);
    }
}

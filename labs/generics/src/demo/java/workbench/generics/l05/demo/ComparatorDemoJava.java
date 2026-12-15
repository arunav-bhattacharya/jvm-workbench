package workbench.generics.l05.demo;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** The Java twin of ComparatorDemo.kt. List.sort takes a Comparator<? super E>. */
public class ComparatorDemoJava {

    static final Comparator<Fruit> BY_WEIGHT = Comparator.comparingInt(Fruit::getGrams);

    static List<String> show(List<? extends Fruit> fruit) {
        return fruit.stream().map(f -> f.getName() + " " + f.getGrams() + " g").toList();
    }

    /** A helper of your own, with ? super at the use. */
    static <T> T lightest(List<T> items, Comparator<? super T> order) {
        T best = items.get(0);
        for (T item : items) if (order.compare(item, best) < 0) best = item;
        return best;
    }

    /** The same helper with no wildcard. */
    static <T> T lightestStrict(List<T> items, Comparator<T> order) {
        T best = items.get(0);
        for (T item : items) if (order.compare(item, best) < 0) best = item;
        return best;
    }

    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
        List<Lemon> lemons = new ArrayList<>(List.of(new Lemon("Eureka", 120), new Lemon("Eureka", 95)));

        List<Apple> sortedApples = new ArrayList<>(apples);
        sortedApples.sort(BY_WEIGHT);     // List<E>.sort(Comparator<? super E>)
        List<Lemon> sortedLemons = new ArrayList<>(lemons);
        sortedLemons.sort(BY_WEIGHT);
        System.out.println(show(sortedApples));
        System.out.println(show(sortedLemons));

        Comparator<? super Apple> forApples = BY_WEIGHT;
        System.out.println("forApples compares Gala with Fuji: " + forApples.compare(apples.get(0), apples.get(1)));

        Apple light = lightest(apples, BY_WEIGHT);
        System.out.println("lightest: " + light);

        // Wrong line 1. Remove the slashes, predict the error, and run.
        // Comparator<Apple> strict = BY_WEIGHT;

        // Wrong line 2. Remove the slashes, predict the error, and run.
        // Apple lost = lightestStrict(apples, BY_WEIGHT);
    }
}

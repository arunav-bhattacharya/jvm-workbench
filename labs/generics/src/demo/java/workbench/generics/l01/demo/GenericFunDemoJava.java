package workbench.generics.l01.demo;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/** Java twin of GenericFunDemo.kt: a method with a blank of its own. */
public class GenericFunDemoJava {

    // <T> before the return type declares the blank. List<T> and T use it.
    static <T> T firstOrNull(List<T> items) {
        return items.isEmpty() ? null : items.get(0);
    }

    // two blanks: T is the item, K is the key. The lambda of the caller decides K.
    static <T, K> Map<K, Integer> countBy(List<T> items, Function<T, K> key) {
        Map<K, Integer> counts = new LinkedHashMap<>();
        for (T item : items) counts.merge(key.apply(item), 1, Integer::sum);
        return counts;
    }

    /** T is the blank of the class. R is the blank of one call of refill. */
    record Jar<T>(T content) {
        <R> Jar<R> refill(Function<T, R> f) { return new Jar<>(f.apply(content)); }
    }

    public static void main(String[] args) {
        String first = firstOrNull(List.of("Gala", "Fuji"));
        System.out.println("first on the list: " + first);
        System.out.println("first of an empty list: " + firstOrNull(List.<Integer>of()));
        System.out.println("by first letter: " + countBy(List.of("Gala", "Fuji", "Granny Smith"), s -> s.charAt(0)));
        Jar<Integer> grams = new Jar<>("180").refill(Integer::parseInt);
        System.out.println("refill: " + (grams.content() + 20) + " g");

        // Wrong moves. Uncomment ONE at a time, predict the result, then run.
        // String name = firstOrNull(List.<String>of()); System.out.println(name.length());
        // String text = firstOrNull(List.of(1, 2));
    }
}

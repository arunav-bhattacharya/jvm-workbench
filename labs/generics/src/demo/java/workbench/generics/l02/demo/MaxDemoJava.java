package workbench.generics.l02.demo;

import java.time.LocalDate;
import java.util.Comparator;

/** Java twin of MaxDemo.kt. The bound T extends Comparable<T> lets the body call compareTo. */
public class MaxDemoJava {

    record Apple(String name, int grams) {}

    static <T extends Comparable<T>> T maxOf2(T a, T b) {
        return a.compareTo(b) >= 0 ? a : b;
    }

    // the form of the JDK: LocalDate is a Comparable<ChronoLocalDate>, and not a Comparable<LocalDate>,
    // so only this version can return a LocalDate
    static <T extends Comparable<? super T>> T maxOf2Flexible(T a, T b) {
        return a.compareTo(b) >= 0 ? a : b;
    }

    /** No bound: the caller gives the order as a Comparator. */
    static <T> T maxWith(T a, T b, Comparator<T> order) {
        return order.compare(a, b) >= 0 ? a : b;
    }

    /** A type of your own with a natural order: by weight. */
    record Grams(int value) implements Comparable<Grams> {
        public int compareTo(Grams other) { return Integer.compare(value, other.value); }
    }

    public static void main(String[] args) {
        System.out.println(maxOf2(180, 150));
        System.out.println(maxOf2("Gala", "Fuji"));
        System.out.println(maxOf2Flexible(LocalDate.of(2026, 11, 2), LocalDate.of(2026, 10, 30)));
        System.out.println(maxOf2(new Grams(180), new Grams(150)));
        // an Apple has no natural order, so the caller says "by weight"
        System.out.println(maxWith(new Apple("Gala", 180), new Apple("Fuji", 150), Comparator.comparingInt(Apple::grams)));

        // Wrong moves. Uncomment ONE at a time, predict the error, then run.
        // System.out.println(maxOf2(1, "a"));
        // System.out.println(maxOf2(new Apple("Gala", 180), new Apple("Fuji", 150)));
        // LocalDate later = maxOf2(LocalDate.of(2026, 11, 2), LocalDate.of(2026, 10, 30));
        // Apple best = java.util.Collections.max(java.util.List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
    }
}

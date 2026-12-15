package workbench.generics.l05.demo;

import java.time.LocalDate;
import java.time.chrono.ChronoLocalDate;

/** The Java twin of ComparableDemo.kt. In Java, the bound itself writes the wildcard: Comparable<? super T>. */
public class ComparableDemoJava {

    static <T extends Comparable<? super T>> T maxOf2(T a, T b) {
        return a.compareTo(b) >= 0 ? a : b;
    }

    /** The same method with no wildcard in the bound. */
    static <T extends Comparable<T>> T maxStrict(T a, T b) {
        return a.compareTo(b) >= 0 ? a : b;
    }

    public static void main(String[] args) {
        // LocalDate implements Comparable<ChronoLocalDate>, and not Comparable<LocalDate>
        LocalDate latest = maxOf2(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 11, 20));
        System.out.println(latest);

        // With no wildcard, T is ChronoLocalDate, and the result is a ChronoLocalDate
        ChronoLocalDate wide = maxStrict(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 11, 20));
        System.out.println(wide);

        // The Kotlin function maxOf2 of ComparableDemo.kt, from Java
        LocalDate fromKotlin = ComparableDemoKt.maxOf2(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 11, 20));
        System.out.println(fromKotlin);

        // Wrong line. Remove the slashes, predict the error, and run.
        // LocalDate lost = maxStrict(LocalDate.of(2026, 3, 1), LocalDate.of(2026, 11, 20));
    }
}

package workbench.generics.l02.demo;

import java.time.LocalDate;

/** Java twin of SpanDemo.kt: a range from start to end, for each type with an order. */
public class SpanDemoJava {

    static class Span<T extends Comparable<? super T>> {
        final T start, end;

        Span(T start, T end) {
            if (start.compareTo(end) > 0) throw new IllegalArgumentException("start " + start + " is after end " + end);
            this.start = start;
            this.end = end;
        }

        /** Each comparison comes from the bound. */
        boolean contains(T value) {
            return start.compareTo(value) <= 0 && value.compareTo(end) <= 0;
        }
    }

    record Grams(int value) implements Comparable<Grams> {
        public int compareTo(Grams other) { return Integer.compare(value, other.value); }
    }

    // Wrong move. Remove the two slashes, predict the error, then run.
    // static class LooseSpan<T> { T start; boolean contains(T value) { return start.compareTo(value) <= 0; } }

    public static void main(String[] args) {
        Span<Integer> frontShelf = new Span<>(150, 250);
        System.out.println("180 g on the front shelf: " + frontShelf.contains(180));
        Span<LocalDate> sale = new Span<>(LocalDate.of(2026, 11, 2), LocalDate.of(2026, 11, 6));
        System.out.println("4 November in the sale: " + sale.contains(LocalDate.of(2026, 11, 4)));
        Span<Grams> heavy = new Span<>(new Grams(150), new Grams(250));
        System.out.println("270 g between 150 g and 250 g: " + heavy.contains(new Grams(270)));
        try {
            new Span<>("b", "a");
        } catch (IllegalArgumentException e) {
            System.out.println("IllegalArgumentException: " + e.getMessage());
        }

        // Wrong move. Remove the two slashes, predict the error, then run.
        // Span<Integer> mixed = new Span<>(1, "z");
    }
}

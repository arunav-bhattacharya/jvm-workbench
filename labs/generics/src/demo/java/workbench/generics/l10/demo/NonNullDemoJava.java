package workbench.generics.l10.demo;

import java.util.Arrays;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Objects;

/**
 * The Java twin of NonNullDemo.kt. A Java type does not say if null is permitted, so Java checks at run time.
 */
public class NonNullDemoJava {

    static <T> T firstNotNullValue(List<T> items) {
        for (T item : items) if (item != null) return item;
        throw new NoSuchElementException("no non-null element");
    }

    static <T> T elvis(T x, T y) { return x != null ? x : Objects.requireNonNull(y); }

    public static void main(String[] args) {
        List<String> varieties = Arrays.asList(null, "Gala", "Fuji");
        String first = firstNotNullValue(varieties);
        String shown = elvis(null, "no note");
        System.out.println("first = " + first + ", shown = " + shown);
        System.out.println("transformed = " + new UpperCaser<String>().transform("Gala"));

        // This line compiles in Java. Remove the slashes, predict the result, and run.
        // String oops = elvis(null, null);
    }
}

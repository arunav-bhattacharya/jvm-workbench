package workbench.generics.l07.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/** The Java twin of MoreStarsDemo.kt. */
public class MoreStarsDemoJava {

    /** Inside this method, the unknown type has a name: T. */
    static <T> void swap(List<T> list, int i, int j) {
        T keep = list.get(i);
        list.set(i, list.get(j));
        list.set(j, keep);
    }

    public static void main(String[] args) {
        List<?> unlabeled = new ArrayList<>(List.of("Gala", "Fuji"));
        swap(unlabeled, 0, 1);
        System.out.println("after swap: " + unlabeled);

        Map<?, ?> note = Map.of("crates", 4);
        System.out.println("note.get(\"crates\") = " + note.get("crates"));   // get takes an Object in Java

        Function<String, ?> length = String::length;
        Object size = length.apply("Gala");                // the argument type is known, and the result is an Object
        System.out.println("length: " + size);
    }

    // Remove the slashes of one line at a time, predict the error, and run.
    // static String callUnknown(Function<?, String> label) { return label.apply(7); }      // wrong line 1
    // static int compareUnknown(Comparable<?> grams) { return grams.compareTo(150); }      // wrong line 2
}

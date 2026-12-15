package workbench.generics.l07.demo;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of StarListDemo.kt. The unbounded wildcard ? is the star of Kotlin. */
public class StarListDemoJava {

    static void printAll(List<?> items) {
        for (Object item : items) System.out.println("  " + item);   // item is an Object
    }

    static int empty(List<?> crate) {
        int n = crate.size();
        crate.clear();                                                 // clear takes no element
        return n;
    }

    public static void main(String[] args) {
        List<String> varieties = new ArrayList<>(List.of("Gala", "Fuji"));
        List<Integer> weights = new ArrayList<>(List.of(180, 150, 120));
        printAll(varieties);
        printAll(weights);

        List<?> unlabeled = varieties;
        Object first = unlabeled.get(0);                               // a read gives an Object
        System.out.println("first = " + first + ", emptied " + empty(varieties) + " names and " + empty(weights) + " weights");

        unlabeled.add(null);                                           // Java allows null here, and Kotlin does not
        System.out.println("after add(null): " + varieties);

        // Remove the slashes of one line at a time, predict the error, and run.
        // unlabeled.add("Eureka");                                   // wrong line 1
        // String name = unlabeled.get(0);                            // wrong line 3
    }
}

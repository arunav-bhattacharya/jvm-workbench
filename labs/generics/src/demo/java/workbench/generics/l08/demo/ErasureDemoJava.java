package workbench.generics.l08.demo;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of ErasureDemo.kt. The two compilers erase type arguments in the same way. */
public class ErasureDemoJava {

    @SuppressWarnings("unchecked")
    public static void main(String[] args) {
        // 1. Two types in the code, and one class when the program runs.
        List<String> varieties = new ArrayList<>();
        List<Integer> weights = new ArrayList<>();
        System.out.println("same class: " + (varieties.getClass() == weights.getClass()) + " (" + varieties.getClass().getName() + ")");

        // 2. The cast passes, because it checks only the class.
        List<String> names = (List<String>) (Object) List.of(180, 150);
        System.out.println("the cast passed, size = " + names.size());

        // 3. The error comes here, where the code needs a String.
        try {
            String first = names.get(0);
            System.out.println(first);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException at the read: " + e.getMessage().split(" \\(")[0]);
        }

        // Wrong line 1. Remove the slashes, predict the error, and run.
        // System.out.println(((Object) varieties) instanceof List<String>);
    }

    // static <T> boolean isErased(Object x) { return x instanceof T; }     // wrong line 2
    // static <T> T make() { return new T(); }                             // wrong line 3
}

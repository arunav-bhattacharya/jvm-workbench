package workbench.functional.l01.demo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Java twin of OrderDependentTests.kt: two tests share a static field, so their order decides the result. */
public class OrderDependentTestsJava {

    // A global: a test can change it at any time.
    static int flourLeft = 700;                  // the grams that are left in the bag

    /** The answer depends on the cupboard, and the cupboard is not in the parameter list. */
    static int flourMissing(int neededGrams) {
        return Math.max(neededGrams - flourLeft, 0);
    }

    /** The same rule with each input as a parameter. */
    static int flourMissing(int neededGrams, int leftGrams) {
        return Math.max(neededGrams - leftGrams, 0);
    }

    static String verdict(int expected, int got) {
        return got == expected ? "pass" : "FAIL (expected " + expected + ", got " + got + ")";
    }

    // Two small tests of the first method. The second test puts a new bag in the cupboard, and leaves it there.
    static String halfBagTest() {
        return verdict(800, flourMissing(1_500));
    }

    static String newBagTest() {
        flourLeft = 1_700;                       // a new 1 kg bag next to the old bag
        return verdict(0, flourMissing(1_500));
    }

    // The same two tests of the second method. Each test brings its own cupboard as a plain value.
    static String halfBagPlainTest() {
        return verdict(800, flourMissing(1_500, 700));
    }

    static String newBagPlainTest() {
        return verdict(0, flourMissing(1_500, 1_700));
    }

    public static void main(String[] args) {
        List<Map.Entry<String, Supplier<String>>> tests = new ArrayList<>(List.of(
                Map.entry("halfBag", OrderDependentTestsJava::halfBagTest),
                Map.entry("newBag", OrderDependentTestsJava::newBagTest),
                Map.entry("halfBag with plain values", OrderDependentTestsJava::halfBagPlainTest),
                Map.entry("newBag with plain values", OrderDependentTestsJava::newBagPlainTest)));
        if (args.length > 0 && args[0].equals("reverse")) Collections.reverse(tests);
        for (var t : tests) System.out.println(t.getKey() + ": " + t.getValue().get());
    }
}

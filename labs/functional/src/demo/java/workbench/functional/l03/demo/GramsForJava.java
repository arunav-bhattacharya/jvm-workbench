package workbench.functional.l03.demo;

import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;

/** Java twin of GramsFor.kt. Partial application and currying with java.util.function.Function. */
public class GramsForJava {

    /** The weight of one liter, in grams (about). The jug gives milliliters, and the scale gives grams. */
    static final Map<String, Integer> WEIGHT_PER_LITER = Map.of("flour", 530, "milk", 1_030, "honey", 1_420);

    static int weight(String ingredient) {
        Integer perLiter = WEIGHT_PER_LITER.get(ingredient);
        if (perLiter == null) throw new IllegalArgumentException("unknown ingredient " + ingredient);
        return perLiter;
    }

    /** The two arguments together. */
    static int grams(String ingredient, int ml) { return ml * weight(ingredient) / 1_000; }

    /** Partial application: give the ingredient now, and get a function of the volume. */
    static Function<Integer, Integer> gramsFor(String ingredient) {
        int perLiter = weight(ingredient);                  // one lookup, at this call
        return ml -> ml * perLiter / 1_000;
    }

    /** The same method with the lookup in the lambda. */
    static Function<Integer, Integer> gramsForLate(String ingredient) {
        return ml -> ml * weight(ingredient) / 1_000;
    }

    /** Currying: take one argument, and return a function that takes the next argument. */
    static final Function<String, Function<Integer, Integer>> CURRIED_GRAMS = ingredient -> ml -> grams(ingredient, ml);

    static void attempt(String label, Supplier<Object> block) {
        try { block.get(); System.out.println(label + ": no error"); }
        catch (IllegalArgumentException e) { System.out.println(label + ": " + e.getMessage()); }
    }

    public static void main(String[] args) {
        Function<Integer, Integer> honey = gramsFor("honey");
        System.out.println("gramsFor(\"honey\").apply(250)            = " + honey.apply(250));
        System.out.println("CURRIED_GRAMS.apply(\"flour\").apply(500) = " + CURRIED_GRAMS.apply("flour").apply(500));
        System.out.println("jugs.stream().map(honey)                = " + List.of(100, 250, 1_000).stream().map(honey).toList());

        // Java has no named arguments. A lambda can give one argument now.
        Function<Integer, Integer> milkGrams = ml -> grams("milk", ml);
        System.out.println("a lambda that fixes milk                = " + milkGrams.apply(250));

        // An ingredient that is not in the table. When does each form fail?
        attempt("gramsFor(\"sand\")", () -> gramsFor("sand"));
        attempt("gramsForLate(\"sand\")", () -> gramsForLate("sand"));
        attempt("gramsForLate(\"sand\").apply(250)", () -> gramsForLate("sand").apply(250));
    }
}

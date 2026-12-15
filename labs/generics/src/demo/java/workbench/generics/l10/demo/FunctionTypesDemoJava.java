package workbench.generics.l10.demo;

import java.math.BigDecimal;
import java.util.function.Consumer;
import java.util.function.Function;

/** The Java twin of FunctionTypesDemo.kt. Function has no variance of its own, so each method writes the wildcards. */
public class FunctionTypesDemoJava {

    static <A, B, C> Function<A, C> andThen(Function<A, ? extends B> first, Function<? super B, ? extends C> second) {
        return a -> second.apply(first.apply(a));
    }

    public static void main(String[] args) {
        // 1. The wildcards accept a second function that takes an Object.
        Function<String, Long> toGrams = s -> new BigDecimal(s).movePointRight(3).longValueExact();   // kilograms to grams
        Function<Object, String> describe = x -> "<" + x + ">";
        Function<String, CharSequence> pipeline = andThen(toGrams, describe);
        System.out.println("pipeline(\"1.25\") = " + pipeline.apply("1.25"));
        System.out.println("the andThen of the JDK: " + toGrams.andThen(describe).apply("0.35"));

        // 2. A listener for each fruit is a listener for apples only with ? super.
        Consumer<Fruit> counter = f -> System.out.println("count " + f.getName());
        Consumer<? super Apple> forApples = counter;
        forApples.accept(new Apple("Gala", 180));

        // Wrong line. Remove the slashes, predict the error, and run.
        // Consumer<Apple> strict = counter;
    }
}

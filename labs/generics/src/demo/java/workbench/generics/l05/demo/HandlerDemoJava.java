package workbench.generics.l05.demo;

import java.util.function.Consumer;
import java.util.function.Function;

/**
 * The Java twin of HandlerDemo.kt. Consumer and Function are invariant interfaces of the JDK.
 * So each use writes the two wildcards: ? super for the input, and ? extends for the output.
 */
public class HandlerDemoJava {
    public static void main(String[] args) {
        Consumer<Fruit> weighAny = f -> System.out.println("scale: " + f + ", " + f.getGrams() + " g");
        Function<Fruit, String> label = f -> "price card for " + f;

        Consumer<? super Apple> weighApple = weighAny;
        Function<? super Apple, ? extends Object> appleLabel = label;
        weighApple.accept(new Apple("Gala", 180));
        System.out.println(appleLabel.apply(new Apple("Fuji", 150)));

        // Wrong line 1. Remove the slashes, predict the error, and run.
        // Consumer<Apple> strict = weighAny;

        // Wrong line 2. Remove the slashes, predict the error, and run.
        // Function<Apple, Object> strictFn = label;
    }
}

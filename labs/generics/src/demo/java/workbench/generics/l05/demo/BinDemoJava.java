package workbench.generics.l05.demo;

import java.util.List;

/**
 * The Java twin of BinDemo.kt. Java has no `in` on a declaration, so Bin<T> stays invariant.
 * The method that accepts "a bin for apples, or for a wider type" says so at the use: ? super.
 * Fruit, Apple and Lemon are the Kotlin types of BinDemo.kt.
 */
public class BinDemoJava {

    interface Bin<T> {
        void drop(T item);
    }

    static final Bin<Fruit> COMPOST = f -> System.out.println("compost: " + f + ", " + f.getGrams() + " g");

    // ? super Apple: a Bin of Apple, or of a supertype of Apple. Without it, the compost bin does not pass.
    static void throwOut(List<Apple> apples, Bin<? super Apple> into) {
        for (Apple a : apples) into.drop(a);
    }

    static void throwOutPlain(List<Apple> apples, Bin<Apple> into) {
        for (Apple a : apples) into.drop(a);
    }

    public static void main(String[] args) {
        List<Apple> bruised = List.of(new Apple("Gala", 180), new Apple("Fuji", 150));
        throwOut(bruised, COMPOST);

        Bin<? super Apple> appleBin = COMPOST;      // the Java form of the Kotlin type Bin<Apple>
        appleBin.drop(new Apple("Fuji", 140));
        COMPOST.drop(new Lemon("Eureka", 120));     // the same bin takes a lemon

        // Wrong line 1. Remove the slashes, predict the error, and run.
        // throwOutPlain(bruised, COMPOST);

        // Wrong line 2. Remove the slashes, predict the error, and run.
        // appleBin.drop(new Lemon("Eureka", 95));
    }
}

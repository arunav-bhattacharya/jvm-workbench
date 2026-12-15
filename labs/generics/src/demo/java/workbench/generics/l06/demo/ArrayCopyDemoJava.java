package workbench.generics.l06.demo;

import java.util.Arrays;

/**
 * The Java twin of ArrayCopyDemo.kt. A Java array is covariant, so a parameter Fruit[] accepts an Apple[].
 * Java has no wildcard for an array. The JVM checks each store when the program runs.
 * Fruit, Apple and Lemon are the Kotlin types of ArrayCopyDemo.kt.
 */
public class ArrayCopyDemoJava {

    static void copyRow(Fruit[] from, Fruit[] to) {
        for (int i = 0; i < from.length; i++) to[i] = from[i];   // the JVM checks this store
    }

    public static void main(String[] args) {
        Apple[] apples = {new Apple("Gala", 180), new Apple("Fuji", 150)};
        Fruit[] window = {new Lemon("Eureka", 120), new Lemon("Eureka", 95)};
        copyRow(apples, window);
        System.out.println("window: " + Arrays.toString(window));

        try {
            copyRow(apples, new Lemon[2]);       // it compiles: a Lemon[] is a Fruit[]
        } catch (ArrayStoreException e) {
            System.out.println("ArrayStoreException: " + e.getMessage());
        }
    }
}

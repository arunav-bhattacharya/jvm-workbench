package workbench.generics.l08.demo;

import java.util.List;

/** The Java twin of LoadDemo.kt. It calls the Kotlin function with the Class object. */
public class LoadDemoJava {

    // The first draft. Remove the slashes, predict the error, and run.
    // static <T> T loadPlain(String text) { return TextReader.INSTANCE.read(text, T.class); }

    static <T> T load(String text, Class<T> type) { return TextReader.INSTANCE.read(text, type); }

    @SuppressWarnings("unchecked")
    public static void main(String[] args) {
        Apple apple = load("Gala 180", Apple.class);
        Lemon lemon = LoadDemoKt.load("Eureka 120", Lemon.class);      // the Kotlin function
        System.out.println("apple = " + apple + ", lemon = " + lemon + ", " + lemon.getGrams() + " g");

        List<Apple> apples = load("Gala 180; Fuji 150", List.class);
        System.out.println("apples has " + apples.size() + " items");
        try {
            for (Apple a : apples) System.out.println(a);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage().split(" \\(")[0]);
        }
    }
}

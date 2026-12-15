package workbench.generics.l10.demo;

import java.util.Collections;
import java.util.List;

/** The Java twin of NothingDemo.kt. Java has no type Nothing, so a generic T takes the type that the caller needs. */
public class NothingDemoJava {

    static <T> T fail(String reason) { throw new IllegalArgumentException(reason); }

    static Long toLongOrNull(String s) {
        try { return Long.valueOf(s); } catch (NumberFormatException e) { return null; }
    }

    public static void main(String[] args) {
        // 1. The compiler takes Long for T.
        Long read = toLongOrNull("180");
        Long grams = read != null ? read : NothingDemoJava.<Long>fail("not a number");
        System.out.println("grams = " + grams);

        // 2. emptyList is a generic method. Each call has its own T, and the JDK gives one object.
        List<Apple> apples = Collections.emptyList();
        List<Lemon> lemons = Collections.emptyList();
        System.out.println("apples = " + apples + ", one object? " + ((Object) apples == lemons));
    }
}

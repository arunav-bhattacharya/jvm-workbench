package workbench.functional.l02.demo;

import java.util.function.IntSupplier;
import java.util.function.IntUnaryOperator;

/** Java twin of Counters.kt. In Java you write the box yourself: an array with one element. */
public class CountersJava {

    /** A closure: the lambda keeps the array after makeCounter has returned. */
    static IntSupplier makeCounter() {
        int[] count = {0};
        return () -> ++count[0];
    }

    // Wrong line: a lambda that changes a local variable.
    // static IntSupplier wrong() { int count = 0; return () -> ++count; }

    /** A closure over two values that do not change. */
    static IntUnaryOperator scaleFor(int guests, int serves) {
        return grams -> grams * guests / serves;
    }

    public static void main(String[] args) {
        IntSupplier a = makeCounter();
        IntSupplier b = makeCounter();
        System.out.println("a: " + a.getAsInt() + ", " + a.getAsInt() + ", " + a.getAsInt());
        System.out.println("b: " + b.getAsInt());

        // Two names for one closure. They share its count.
        IntSupplier friend = a;
        System.out.println("friend: " + friend.getAsInt() + ", a: " + a.getAsInt());

        IntUnaryOperator forSix = scaleFor(6, 4);
        System.out.println("forSix(200) = " + forSix.applyAsInt(200) + ", forSix(250) = " + forSix.applyAsInt(250));

        // The place of the count: the field of the lambda object of `a`.
        System.out.println("the lambda has one field, of type " + a.getClass().getDeclaredFields()[0].getType().getSimpleName());
    }
}

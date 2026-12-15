package workbench.functional.l02.demo;

import java.util.List;
import java.util.function.BiPredicate;
import java.util.function.IntConsumer;
import java.util.function.IntFunction;
import java.util.function.Predicate;

/**
 * Java twin of FourWays.kt. Each value is an object of a functional interface, here Predicate<Integer>.
 * The Kotlin type with a receiver, Int.() -> Boolean, has no twin in Java.
 */
public class FourWaysJava {

    // 1. A lambda.
    static final Predicate<Integer> TOO_SLOW_LAMBDA = minutes -> minutes > 60;

    // 2. An anonymous class.
    static final Predicate<Integer> TOO_SLOW_ANON = new Predicate<>() {
        @Override
        public boolean test(Integer minutes) {
            if (minutes < 0) return true;          // a negative time is an error, so report it too
            return minutes > 60;
        }
    };

    // 3. A reference to a method with a name.
    static boolean isTooSlow(Integer minutes) { return minutes > 60; }
    static final Predicate<Integer> TOO_SLOW_REF = FourWaysJava::isTooSlow;

    // 4. An object of a class that implements the interface.
    static final class TooSlow implements Predicate<Integer> {
        private final int maxMinutes;
        TooSlow(int maxMinutes) { this.maxMinutes = maxMinutes; }
        @Override public boolean test(Integer minutes) { return minutes > maxMinutes; }
    }

    // In a Java lambda with a body, `return` leaves only the lambda.
    static final Predicate<Integer> TOO_SLOW_RETURN = minutes -> { if (minutes < 0) return true; return minutes > 60; };

    // Three more references. An unbound reference takes the object as its first parameter.
    record Guest(int patience) {
        boolean waits(int minutes) { return minutes <= patience; }
    }
    static final BiPredicate<Guest, Integer> UNBOUND = Guest::waits;
    static final Predicate<Integer> BOUND = new Guest(30)::waits;
    static final IntFunction<Guest> NEW_GUEST = Guest::new;

    // A callback that the caller can leave out. The type does not say it: null is a habit, and not a rule.
    static boolean check(int minutes, Predicate<Integer> rule, IntConsumer onHit) {
        boolean hit = rule.test(minutes);
        if (hit && onHit != null) onHit.accept(minutes);
        return hit;
    }

    public static void main(String[] args) {
        List<Predicate<Integer>> rules = List.of(TOO_SLOW_LAMBDA, TOO_SLOW_ANON, TOO_SLOW_REF, new TooSlow(60));
        for (int minutes : new int[] {45, 90, -5}) {
            System.out.println(minutes + " -> " + rules.stream().map(rule -> rule.test(minutes)).toList());
        }
        System.out.println("with a return in the lambda, -5 -> " + TOO_SLOW_RETURN.test(-5));
        System.out.println("unbound: " + UNBOUND.test(new Guest(30), 45) + ", bound: " + BOUND.test(45)
                + ", constructor: " + NEW_GUEST.apply(30).patience());
        check(90, TOO_SLOW_REF, m -> System.out.println("callback: " + m + " minutes is too slow"));
        System.out.println("no callback: " + check(90, TOO_SLOW_REF, null));
    }
}

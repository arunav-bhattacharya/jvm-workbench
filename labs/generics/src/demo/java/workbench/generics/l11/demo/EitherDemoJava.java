package workbench.generics.l11.demo;

import java.util.function.Function;

/**
 * Java twin of EitherDemo.kt, with a sealed interface and records.
 * Java has no Nothing, so a Left has an R that it does not use, and mapLeft makes a new Right.
 */
public class EitherDemoJava {

    sealed interface Either<L, R> permits Left, Right {}
    record Left<L, R>(L value) implements Either<L, R> {}
    record Right<L, R>(R value) implements Either<L, R> {}

    static <L, R, L2> Either<L2, R> mapLeft(Either<L, R> e, Function<? super L, ? extends L2> f) {
        return switch (e) {
            case Left<L, R> l -> new Left<>(f.apply(l.value()));
            case Right<L, R> r -> new Right<>(r.value());        // r is an Either<L, R>, not an Either<L2, R>
            // case Right<L, R> r -> r;                          // wrong line, in the place of the line above
        };
    }

    static <L, R, T> T fold(Either<L, R> e, Function<? super L, ? extends T> onLeft, Function<? super R, ? extends T> onRight) {
        return switch (e) {
            case Left<L, R> l -> onLeft.apply(l.value());
            case Right<L, R> r -> onRight.apply(r.value());
        };
    }

    static Either<String, Long> parseGrams(String text) {
        try {
            return new Right<>(Long.parseLong(text));
        } catch (NumberFormatException ex) {
            return new Left<>("not a number: " + text);
        }
    }

    public static void main(String[] args) {
        Either<String, Long> ok = parseGrams("180");
        Either<String, Long> bad = parseGrams("a handful");
        System.out.println(EitherDemoJava.<String, Long, String>fold(ok, l -> "error: " + l, r -> "grams: " + r));
        System.out.println(mapLeft(bad, String::toUpperCase));
        Object same = mapLeft(ok, String::length);
        System.out.println("mapLeft of a Right, the same object? " + (same == ok));

        Either<? extends Object, ? extends Number> wider = ok;     // Java: the wildcards are here
        System.out.println("wider = " + wider);
    }
}

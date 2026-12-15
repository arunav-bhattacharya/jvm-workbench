package workbench.functional.l07.demo;

import java.util.List;
import java.util.Map;
import workbench.functional.l07.demo.EitherDemoJava.Amount;
import workbench.functional.l07.demo.EitherDemoJava.FormError;
import workbench.functional.l07.demo.EitherDemoJava.Invalid;
import workbench.functional.l07.demo.EitherDemoJava.Valid;
import workbench.functional.l07.demo.OutcomeJava.Err;
import workbench.functional.l07.demo.OutcomeJava.Ok;
import workbench.functional.l07.demo.OutcomeJava.Outcome;

/** The same button with the sealed types of the other demos. */
public class OrderScreenJava {
    sealed interface ShopError {}
    record OutOfStock() implements ShopError {}
    record TooLate(int minutes) implements ShopError {}

    /** Each failure that the screen can show: all the errors of the line, or the first error of the shop. */
    sealed interface ScreenError {}
    record BadLine(List<FormError> errors) implements ScreenError {}
    record NoOrder(ShopError error) implements ScreenError {}

    /** The shop has 1,000 g, and a basket of more than 600 g needs the late van. */
    static Outcome<ScreenError, Integer> basketFor(Amount line) {
        return line.amount() <= 1_000 ? new Ok<>(line.amount()) : new Err<>(new NoOrder(new OutOfStock()));
    }
    static int minutesFor(int basketGrams) { return basketGrams > 600 ? 150 : 45; }

    /** First check the line and collect each error. Then stop at the first error of the shop. */
    static Outcome<ScreenError, String> orderIt(int amount, String unit) {
        return switch (EitherDemoJava.accumulate(amount, unit)) {
            case Invalid<Amount> bad -> new Err<>(new BadLine(bad.errors()));
            case Valid<Amount> good -> basketFor(good.value()).andThen(basket -> {
                int minutes = minutesFor(basket);
                if (minutes >= 120) return new Err<>(new NoOrder(new TooLate(minutes)));
                return new Ok<>(good.value().amount() + " " + good.value().unit() + " in " + minutes + " minutes");
            });
        };
    }

    /** The one place that makes text from an error. A new error stops the compile here. */
    static String message(ScreenError error) {
        return switch (error) {
            case BadLine b -> "Correct " + b.errors().size() + " thing(s) in this line";
            case NoOrder n -> switch (n.error()) {
                case OutOfStock o -> "The shop does not have it";
                case TooLate t -> "It comes in " + t.minutes() + " minutes, after your guests";
            };
        };
    }

    public static void main(String[] args) {
        for (var line : List.of(Map.entry(250, "g"), Map.entry(-5, "oz"), Map.entry(250, "oz"), Map.entry(5_000, "g"), Map.entry(800, "g"))) {
            String text = switch (orderIt(line.getKey(), line.getValue())) {
                case Ok<ScreenError, String> ok -> ok.value();
                case Err<ScreenError, String> err -> message(err.error());
            };
            System.out.println(line.getKey() + " " + line.getValue() + ": " + text);
        }
    }
}

package workbench.functional.l02.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Function;

/** Java twin of ChecksAsValues.kt. A check is a Function<Dish, Problem> that returns null when the dish passes. */
public class ChecksAsValuesJava {

    record Dish(String name, int minutes, String diet, String main, boolean nuts) {}
    record Problem(String check, String dish) {}

    // Each check is a value: a lambda in a field.
    static final Function<Dish, Problem> READY_IN_AN_HOUR =
            d -> d.minutes() > 60 ? new Problem("too-slow", d.name()) : null;
    static final Function<Dish, Problem> AUTUMN_ONLY =
            d -> Set.of("pumpkin", "leek", "apple", "mushroom").contains(d.main()) ? null : new Problem("out-of-season", d.name());
    static final Function<Dish, Problem> MEAT_FREE =
            d -> d.diet().equals("meat") ? new Problem("has-meat", d.name()) : null;
    static final Function<Dish, Problem> NO_NUTS =
            d -> d.nuts() ? new Problem("has-nuts", d.name()) : null;

    // Each guest has a list. A new check for one guest changes no line above.
    static final List<Function<Dish, Problem>> EVERYONE = List.of(READY_IN_AN_HOUR, AUTUMN_ONLY);
    static final List<Function<Dish, Problem>> FOR_SAM = plus(EVERYONE, MEAT_FREE);   // Sam is vegetarian
    static final List<Function<Dish, Problem>> FOR_ALEX =                             // Alex cannot eat nuts
            List.of(NO_NUTS, READY_IN_AN_HOUR, AUTUMN_ONLY);

    static <T> List<T> plus(List<T> list, T extra) {
        List<T> copy = new ArrayList<>(list);
        copy.add(extra);
        return List.copyOf(copy);
    }

    // A function that takes any object fits only through `? super Dish`, or with a method reference.
    static final Function<Object, Problem> LOG_ALL = thing -> { System.out.println("  looked at " + thing); return null; };
    static final List<Function<Dish, Problem>> WITH_LOG = List.of(LOG_ALL::apply, READY_IN_AN_HOUR);

    /** Runs the checks in order, and stops at the first problem. The call of a check is `apply`. */
    static Problem firstProblem(Dish d, List<Function<Dish, Problem>> checks) {
        for (Function<Dish, Problem> check : checks) {
            Problem p = check.apply(d);
            if (p != null) return p;
        }
        return null;
    }

    static String name(Problem p) {
        return p == null ? "ok" : p.check();
    }

    public static void main(String[] args) {
        List<Dish> dishes = List.of(
                new Dish("pumpkin soup", 40, "vegan", "pumpkin", false),
                new Dish("slow roast", 180, "meat", "beef", false),
                new Dish("leek and bacon tart", 50, "meat", "leek", false),
                new Dish("strawberry cake", 45, "vegetarian", "strawberry", true));
        for (Dish d : dishes) {
            System.out.println(d.name() + ": everyone=" + name(firstProblem(d, EVERYONE))
                    + ", Sam=" + name(firstProblem(d, FOR_SAM)) + ", Alex=" + name(firstProblem(d, FOR_ALEX)));
        }
        firstProblem(dishes.get(0), WITH_LOG);
    }
}

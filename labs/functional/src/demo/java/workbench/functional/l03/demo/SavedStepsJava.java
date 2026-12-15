package workbench.functional.l03.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/** Java twin of SavedSteps.kt. */
public class SavedStepsJava {

    /** One saved adjustment of a cook: its kind, and a number. */
    record Row(String kind, int value) {}

    static final List<Row> MY_ROWS = List.of(
            new Row("less", 10),        // 10 % less
            new Row("atLeast", 10),     // not less than 10 g
            new Row("atMost", 300));    // not more than 300 g

    /** One row becomes one function. Nothing is weighed at this point. */
    static Function<Integer, Integer> toStep(Row row) {
        return switch (row.kind()) {
            case "less" -> g -> g * (100 - row.value()) / 100;
            case "atLeast" -> g -> Math.max(g, row.value());
            case "atMost" -> g -> Math.min(g, row.value());
            default -> throw new IllegalArgumentException("unknown kind " + row.kind());
        };
    }

    /** The converter of the ingredient, and then each step, as one function. */
    static Function<Integer, Integer> measure(String ingredient, List<Row> rows) {
        return rows.stream().map(SavedStepsJava::toStep).reduce(GramsForJava.gramsFor(ingredient), Function::andThen);
    }

    public static void main(String[] args) {
        Function<Integer, Integer> honey = measure("honey", MY_ROWS);
        for (int ml : new int[] {250, 5, 100}) System.out.println(ml + " ml of honey -> " + honey.apply(ml) + " g");
        List<Row> more = new ArrayList<>(MY_ROWS);
        more.add(new Row("doble", 2));
        try {
            measure("honey", more);
        } catch (IllegalArgumentException e) {
            System.out.println("at the build of the function: " + e.getMessage());
        }
    }
}

package workbench.functional.l05.demo;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.function.IntFunction;
import java.util.stream.IntStream;

/** The same report with Java streams. */
public class UnknownFoodJava {
    /** One ingredient line of a recipe, and its row in the report. */
    record FoodLine(int recipeId, String ingredient, int grams) {}
    record Check(int recipeId, String ingredient, Integer kcal) {}

    static final Map<String, Integer> KCAL = Map.of("flour", 364, "sugar", 387, "butter", 717);
    static final List<String> KNOWN = List.of("flour", "sugar", "butter");

    /** Two million lines. Each thousandth line has an ingredient that the table does not know. */
    static final List<FoodLine> LINES = IntStream.range(0, 2_000_000)
            .mapToObj(i -> new FoodLine(i / 8, i % 1_000 == 999 ? "sumac" : KNOWN.get(i % 3), 10 + i % 490)).toList();

    static int read = 0;
    static int built = 0;
    static Check check(FoodLine line) { built++; return new Check(line.recipeId(), line.ingredient(), KCAL.get(line.ingredient())); }

    /** A list after the first step, as in a Kotlin List chain. */
    static List<Check> unknownEager(int n) {
        List<Check> all = LINES.stream().map(l -> { read++; return check(l); }).toList();
        return all.stream().filter(c -> c.kcal() == null).limit(n).toList();
    }

    /** The same steps, one line at a time. */
    static List<Check> unknownLazy(int n) {
        return LINES.stream()
                .map(l -> { read++; return check(l); })
                .filter(c -> c.kcal() == null)
                .limit(n)
                .toList();
    }

    /** The cheap test first, so that only an unknown ingredient gets a Check. */
    static List<Check> unknownCheapTestFirst(int n) {
        return LINES.stream()
                .filter(l -> { read++; return !KCAL.containsKey(l.ingredient()); })
                .map(UnknownFoodJava::check)
                .limit(n)
                .toList();
    }

    /** The heaviest unknown lines: the sort needs each line before it can give the first one. */
    static List<Check> unknownHeaviest(int n) {
        return LINES.stream()
                .filter(l -> { read++; return !KCAL.containsKey(l.ingredient()); })
                .sorted(Comparator.comparingInt(FoodLine::grams).reversed())
                .limit(n)
                .map(UnknownFoodJava::check)
                .toList();
    }

    static void report(String name, IntFunction<List<Check>> find) {
        read = 0; built = 0;
        List<Check> found = find.apply(20);
        System.out.printf("%-18s read %,9d lines, built %,9d checks, found %d%n", name, read, built, found.size());
    }

    public static void main(String[] args) {
        report("List, then stream", UnknownFoodJava::unknownEager);
        report("Stream", UnknownFoodJava::unknownLazy);
        report("cheap test first", UnknownFoodJava::unknownCheapTestFirst);
        report("heaviest 20", UnknownFoodJava::unknownHeaviest);
    }
}

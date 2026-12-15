package workbench.functional.l01.demo;

import java.util.List;

/** Java twin of Expressions.kt. In Java, `if` and `try` are statements. The switch expression is the expression form. */
public class ExpressionsJava {

    // A recipe book marks each recipe with one, two or three stars.
    enum Difficulty { EASY, MEDIUM, HARD }

    /** Statement form: declare a variable, and give it a value in each branch. */
    static Difficulty difficultyStatement(int stars) {
        Difficulty level;
        if (stars == 1) level = Difficulty.EASY;
        else if (stars == 2) level = Difficulty.MEDIUM;
        else level = Difficulty.HARD;
        return level;
    }

    /** Expression form: the switch expression is the value. */
    static Difficulty difficultyOf(int stars) {
        return switch (stars) {
            case 1 -> Difficulty.EASY;
            case 2 -> Difficulty.MEDIUM;
            default -> Difficulty.HARD;
        };
    }

    /** A switch expression on an enum with each case has no `default`. */
    static int minutesFor(Difficulty level) {
        return switch (level) {
            case EASY -> 15;
            case MEDIUM -> 40;
            case HARD -> 90;
        };
    }

    /** `try` is a statement in Java, so the value leaves through a `return` in each block. */
    static int parseGrams(String raw) {
        try {
            return Integer.parseInt(raw);
        } catch (NumberFormatException e) {
            return -1;
        } finally {
            System.out.println("  finally ran for \"" + raw + "\"");
        }
    }

    // Wrong line 1: a switch expression on an int, with no `default`.
    // static Difficulty wrong1(int stars) { return switch (stars) { case 1 -> Difficulty.EASY; case 2 -> Difficulty.MEDIUM; }; }

    // Wrong line 2: a switch expression on the enum, with one case less.
    // static int wrong2(Difficulty level) { return switch (level) { case EASY -> 15; case MEDIUM -> 40; }; }

    // Wrong line 3: the statement form with one branch less.
    // static Difficulty wrong3(int stars) { Difficulty level; if (stars == 1) level = Difficulty.EASY; return level; }

    // Wrong line 4: `try` in the place of a value.
    // static int wrong4(String raw) { int grams = try { Integer.parseInt(raw); } catch (NumberFormatException e) { -1; }; return grams; }

    // Wrong line 5: `if` in the place of a value.
    // static int wrong5(boolean fresh) { int grams = if (fresh) { 700; } else { 0; }; return grams; }

    public static void main(String[] args) {
        for (int stars : List.of(1, 2, 3)) {
            Difficulty level = difficultyOf(stars);
            System.out.println(stars + " stars -> " + level + ", " + minutesFor(level) + " min (statement form: " + difficultyStatement(stars) + ")");
        }
        System.out.println("parseGrams(\"250\") = " + parseGrams("250"));
        System.out.println("parseGrams(\"25O\") = " + parseGrams("25O"));      // typed with a letter O
    }
}

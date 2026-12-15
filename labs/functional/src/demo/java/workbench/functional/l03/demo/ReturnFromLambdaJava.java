package workbench.functional.l03.demo;

import java.util.List;

/** Java twin of ReturnFromLambda.kt. In Java, `return` in a lambda leaves only the lambda. */
public class ReturnFromLambdaJava {

    /** To leave the method early, use a loop. */
    static Integer firstHeavy(List<Integer> grams) {
        for (int g : grams) {
            System.out.println("  looks at " + g);
            if (g > 100) return g;
        }
        return null;
    }

    static void printLight(List<Integer> grams) {
        grams.forEach(g -> {
            if (g > 100) return;
            System.out.println("  light: " + g);
        });
        System.out.println("  end of printLight");
    }

    public static void main(String[] args) {
        List<Integer> grams = List.of(50, 250, 30);
        System.out.println("firstHeavy: " + firstHeavy(grams));
        System.out.println("printLight:");
        printLight(grams);
    }
}

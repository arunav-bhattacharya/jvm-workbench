package workbench.functional.l01.demo;

import java.util.List;

/** Java twin of ReplaceTheCall.kt: a call and its value give the same program only when the call is pure. */
public class ReplaceTheCallJava {

    /** Pure: the result depends only on the argument, and the call changes nothing. */
    static int batterGrams(int pancakes) {
        // System.out.println("weighing batter");    // a side effect: remove the slashes, and count the lines
        return pancakes * 55;
    }

    /** Impure: the call takes one egg out of the fridge. This fake fridge counts the eggs. */
    static int taken = 0;

    static String takeEgg() {
        taken++;
        return "egg_" + taken;
    }

    public static void main(String[] args) {
        // 1. A call of a pure method and its value give the same program.
        int b = batterGrams(8);
        System.out.println("batterGrams(8) + batterGrams(8) = " + (batterGrams(8) + batterGrams(8)));
        System.out.println("int b = batterGrams(8); b + b   = " + (b + b));

        // 2. The same change on an impure call gives a different program.
        String e = takeEgg();
        System.out.println("String e = takeEgg(); List.of(e, e) -> " + List.of(e, e) + ", eggs taken: " + taken);

        taken = 0;
        List<String> both = List.of(takeEgg(), takeEgg());
        System.out.println("List.of(takeEgg(), takeEgg())       -> " + both + ", eggs taken: " + taken);
    }
}

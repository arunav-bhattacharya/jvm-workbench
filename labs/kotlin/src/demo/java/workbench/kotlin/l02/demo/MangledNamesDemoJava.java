package workbench.kotlin.l02.demo;

/** Java twin of MangledNamesDemo.kt: the functions that Java can call, and one that it cannot. */
public class MangledNamesDemoJava {
    public static void main(String[] args) {
        System.out.println(MangledNamesDemoKt.describe("order-7781"));   // always the String function
        long grams = MangledNamesDemoKt.heaviest();                      // a plain long: the unit is gone
        System.out.println(grams);

        // Wrong move. Remove the two slashes, write the message that you expect, then run.
        // new Scale(2_500L);
    }
}

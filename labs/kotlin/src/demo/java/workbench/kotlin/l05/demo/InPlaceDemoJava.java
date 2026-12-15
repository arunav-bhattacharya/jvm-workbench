package workbench.kotlin.l05.demo;

import java.util.function.IntSupplier;

/**
 * Java twin of InPlaceDemo.kt. A Java lambda cannot give a value to a local variable of the method around it,
 * so the step gives its result back.
 */
public class InPlaceDemoJava {
    static int step(String name, IntSupplier block) {
        System.out.println("step: " + name);
        return block.getAsInt();
    }

    public static void main(String[] args) {
        int sheets = step("count the sheets", () -> 250 * 2);
        System.out.println("sheets = " + sheets);
    }
}

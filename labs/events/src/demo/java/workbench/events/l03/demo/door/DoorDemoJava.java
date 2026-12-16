package workbench.events.l03.demo.door;

import java.util.function.LongSupplier;

/** Java calls the two doors of the Kotlin object Prices in DoorDemo.kt. */
public class DoorDemoJava {
    public static void main(String[] args) {
        System.out.println("2,500 g:          " + Prices.price(2_500) + " cents");
        show("@JvmName:", () -> Prices.priceOfWeight(-5_000));       // a raw long goes in
        show("facade:", () -> Prices.price(-5_000));
    }

    static void show(String name, LongSupplier price) {
        try {
            System.out.printf("%-17s %d cents for -5,000 g%n", name, price.getAsLong());
        } catch (IllegalArgumentException e) {
            System.out.printf("%-17s refused: %s%n", name, e.getMessage());
        }
    }
}

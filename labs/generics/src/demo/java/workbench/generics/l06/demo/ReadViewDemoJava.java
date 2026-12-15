package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of ReadViewDemo.kt. The wildcard ? extends is the out-projection of Kotlin. */
public class ReadViewDemoJava {

    static int totalGrams(List<? extends Fruit> crate) {
        int sum = 0;
        for (Fruit f : crate) sum += f.getGrams();         // a read gives a Fruit
        // crate.add(new Apple("Gala", 180));             // wrong line 1
        // Apple first = crate.get(0);                    // wrong line 2
        return sum;
    }

    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
        List<Lemon> lemons = new ArrayList<>(List.of(new Lemon("Eureka", 120)));
        System.out.println("apples: " + totalGrams(apples) + " g, lemons: " + totalGrams(lemons) + " g");

        List<? extends Fruit> view = apples;               // the same wildcard on a variable
        view.remove(0);                                    // remove(int) takes an int, and no T
        System.out.println("after remove through the view: " + apples);
        view.clear();                                      // clear takes nothing
        System.out.println("after clear through the view: " + apples);

        // Wrong line 3. Remove the slashes, predict the error, and run.
        // List<Fruit> strict = apples;
    }
}

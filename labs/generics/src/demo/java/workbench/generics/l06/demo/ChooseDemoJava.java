package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.List;

/**
 * The Java twin of ChooseDemo.kt. Java has only use-site variance. So each class is invariant, as Crate is, and
 * each method that only reads or only writes has a wildcard.
 */
public class ChooseDemoJava {

    static final class Crate<T> {
        private final List<T> items = new ArrayList<>();
        void put(T item) { items.add(item); }
        T top() { return items.get(items.size() - 1); }
    }

    // only takes out: ? extends
    static String topName(Crate<? extends Fruit> crate) { return crate.top().getName(); }

    // only puts apples in: ? super
    static void putApple(Crate<? super Apple> crate, String name, int grams) {
        crate.put(new Apple(name, grams));
    }

    public static void main(String[] args) {
        Crate<Apple> apples = new Crate<>();
        Crate<Fruit> mixed = new Crate<>();
        mixed.put(new Lemon("Eureka", 120));

        putApple(apples, "Gala", 180);
        putApple(mixed, "Fuji", 150);
        System.out.println(topName(apples) + " " + topName(mixed));

        // Wrong line. Remove the slashes, predict the error, and run.
        // Crate<Fruit> strict = apples;
    }
}

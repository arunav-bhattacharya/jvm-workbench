package workbench.generics.l01.demo;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;

/** Java twin of StoreroomDemo.kt: a storeroom that keeps one kind of item under a label. */
public class StoreroomDemoJava {

    record Apple(String variety, int grams) {}
    record Lemon(String variety, int grams) {}

    static class Storeroom<T> {
        private final Map<String, T> boxes = new HashMap<>();

        void put(String label, T item) { boxes.put(label, item); }
        T get(String label) { return boxes.get(label); }        // null when the label has no box

        // no <T> here: this method uses the T of the class
        T getOrPut(String label, Supplier<T> fill) {
            T stored = boxes.get(label);
            if (stored != null) return stored;
            T item = fill.get();
            boxes.put(label, item);
            return item;
        }
    }

    public static void main(String[] args) {
        Storeroom<Apple> apples = new Storeroom<>();
        apples.put("shelf 2", new Apple("Gala", 180));
        Apple gala = apples.get("shelf 2");                     // no cast
        System.out.println("shelf 2: " + gala);
        System.out.println("back corner: " + apples.get("back corner"));
        System.out.println("shelf 3: " + apples.getOrPut("shelf 3", () -> new Apple("Fuji", 150)));
        System.out.println("shelf 3 again: " + apples.getOrPut("shelf 3", () -> new Apple("Braeburn", 240)));

        // Wrong move. Remove the two slashes, predict the error, then run.
        // apples.put("shelf 2", new Lemon("Eureka", 120));
    }
}

package workbench.generics.l11.demo;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Java twin of LeakyKeyDemo.kt. Java has no out, so the mistake is the ? extends in set. */
public class LeakyKeyDemoJava {

    static final class LeakyAttributes {
        private final Map<TypedKeysDemoJava.Key<?>, Object> values = new HashMap<>();
        <T> void set(TypedKeysDemoJava.Key<? extends T> key, T value) { values.put(key, value); }
        @SuppressWarnings("unchecked")
        <T> T get(TypedKeysDemoJava.Key<T> key) { return (T) values.get(key); }
    }

    public static void main(String[] args) {
        LeakyAttributes leaky = new LeakyAttributes();

        leaky.set(TypedKeysDemoJava.VARIETIES, 42);        // it compiles: T is Object here
        System.out.println("42 is in the place of the varieties");
        try {
            List<String> varieties = leaky.get(TypedKeysDemoJava.VARIETIES);
            System.out.println(varieties.get(0));
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage().split(" \\(")[0]);
        }
    }
}

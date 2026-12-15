package workbench.generics.l11.demo;

import java.util.Map;
import workbench.generics.l11.demo.BellBoardDemoJava.Bells;
import workbench.generics.l11.demo.EitherDemoJava.Either;
import workbench.generics.l11.demo.EitherDemoJava.Left;
import workbench.generics.l11.demo.EitherDemoJava.Right;
import workbench.generics.l11.demo.TypedKeysDemoJava.Attributes;
import workbench.generics.l11.demo.TypedKeysDemoJava.Key;
import workbench.generics.l11.demo.TypedKeysDemoJava.TypeRef;

/** Java twin of DeliveryDemo.kt. */
public class DeliveryDemoJava {

    static final Key<String> LAST_PROBLEM = Key.of("last problem", new TypeRef<String>() {});

    static Either<String, Fruit> readNote(Map<String, Object> note) {
        if (!(note.get("name") instanceof String name)) return new Left<>("no name");
        if (!(note.get("grams") instanceof Integer grams)) return new Left<>("no weight for " + name);
        Object kind = note.get("kind");
        if ("apple".equals(kind)) return new Right<>(new Apple(name, grams));
        if ("lemon".equals(kind)) return new Right<>(new Lemon(name, grams));
        return new Left<>("no bell for " + kind);
    }

    static void receive(Map<String, Object> note, Bells bells, Attributes today) {
        switch (readNote(note)) {
            case Right<String, Fruit> r -> bells.ring(r.value());
            case Left<String, Fruit> l -> today.set(LAST_PROBLEM, l.value());
        }
    }

    public static void main(String[] args) {
        Bells bells = new Bells();
        Attributes today = new Attributes();
        bells.listen(Apple.class, a -> System.out.println("sign for " + a.getName()));
        bells.listen(Fruit.class, f -> System.out.println("stock: " + f.getGrams() + " g more"));

        receive(Map.of("kind", "apple", "name", "Gala", "grams", 180), bells, today);
        receive(Map.of("kind", "apple", "name", "Fuji"), bells, today);
        System.out.println("last problem: " + today.get(LAST_PROBLEM));
    }
}

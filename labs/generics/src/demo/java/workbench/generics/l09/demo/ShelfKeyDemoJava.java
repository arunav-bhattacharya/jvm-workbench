package workbench.generics.l09.demo;

import java.lang.reflect.Type;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import workbench.generics.l09.demo.TypeTokenDemoJava.TypeRef;

/** The Java twin of ShelfKeyDemo.kt. Java has no typeOf, so the full type comes from the TypeRef of TypeTokenDemoJava. */
public class ShelfKeyDemoJava {
    public static void main(String[] args) {
        Shelf<Apple> apples = new Shelf<>(List.of(new Apple("Gala", 180)));
        Shelf<Lemon> lemons = new Shelf<>(List.of(new Lemon("Eureka", 120)));

        // 1. The key is a class. The two shelves have one class, so the second card replaces the first.
        Map<Class<?>, Object> byClass = new HashMap<>();
        byClass.put(apples.getClass(), apples);
        byClass.put(lemons.getClass(), lemons);
        System.out.println("by class: cards = " + byClass.size() + ", and Shelf gives " + byClass.get(Shelf.class));

        // 2. The key is a full type. Each shelf has its own card.
        Map<Type, Object> byType = new HashMap<>();
        byType.put(new TypeRef<Shelf<Apple>>() {}.type, apples);
        byType.put(new TypeRef<Shelf<Lemon>>() {}.type, lemons);
        System.out.println("by type: cards = " + byType.size() + ", and Shelf<Apple> gives " + byType.get(new TypeRef<Shelf<Apple>>() {}.type));

        // 3. The key must be the same type, with the same arguments.
        System.out.println("Shelf<Fruit> gives " + byType.get(new TypeRef<Shelf<Fruit>>() {}.type));
    }
}

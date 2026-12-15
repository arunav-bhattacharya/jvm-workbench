package workbench.generics.l11.demo;

import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/** Java twin of BellWalkDemo.kt. */
public class BellWalkDemoJava {

    static final Map<Class<?>, String> NAMES = Map.of(Apple.class, "sign-writer", Fruit.class, "stock-keeper");

    static Set<Class<?>> kinds(Class<?> type) {
        Set<Class<?>> found = new LinkedHashSet<>();
        found.add(type);
        for (Class<?> i : type.getInterfaces()) found.addAll(kinds(i));
        if (type.getSuperclass() != null) found.addAll(kinds(type.getSuperclass()));
        return found;
    }

    public static void main(String[] args) {
        Fruit item = new Apple("Gala", 180);
        System.out.println("the exact class: " + List.of(NAMES.get(item.getClass())));
        System.out.println("with the supertypes: " + kinds(item.getClass()).stream().map(NAMES::get).filter(Objects::nonNull).toList());
    }
}

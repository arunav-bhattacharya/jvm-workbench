package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of WriteViewDemo.kt. The wildcard ? super is the in-projection of Kotlin. */
public class WriteViewDemoJava {

    static void restock(List<? super Apple> crate, int count) {
        Object first = crate.isEmpty() ? null : crate.get(0);              // a read compiles, and gives only an Object
        System.out.println("first is " + first);
        // Apple firstApple = crate.get(0);                                // wrong line 1
        for (int i = 0; i < count; i++) crate.add(new Apple("Gala", 180));   // an Apple goes in
    }

    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Fuji", 150)));
        List<Fruit> fruit = new ArrayList<>(List.of(new Lemon("Eureka", 120)));
        List<Object> anything = new ArrayList<>(List.of("a paper bag"));
        restock(apples, 1);
        restock(fruit, 2);
        restock(anything, 2);
        System.out.println("apples = " + apples + ", fruit = " + fruit + ", anything = " + anything);

        // Wrong line 2. A crate of lemons cannot take an apple.
        List<Lemon> lemons = new ArrayList<>(List.of(new Lemon("Eureka", 95)));
        // restock(lemons, 1);
    }
}

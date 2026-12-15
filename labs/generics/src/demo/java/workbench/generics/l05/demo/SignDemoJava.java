package workbench.generics.l05.demo;

import java.util.ArrayList;
import java.util.List;

/**
 * The Java twin of SignDemo.kt. A Java interface has no check of positions: this bin has a drop and a peek.
 * The check comes at the use. Through a ? super view, a value goes in, and a read gives only an Object.
 */
public class SignDemoJava {

    interface SortingBin<T> {
        void drop(T item);
        T peek();
    }

    static final class ListBin<T> implements SortingBin<T> {
        private final List<T> items = new ArrayList<>();
        public void drop(T item) { items.add(item); }
        public T peek() { return items.get(items.size() - 1); }
    }

    public static void main(String[] args) {
        SortingBin<Fruit> fruitBin = new ListBin<>();
        fruitBin.drop(new Lemon("Eureka", 120));

        SortingBin<? super Apple> view = fruitBin;
        view.drop(new Apple("Gala", 180));          // a value goes in
        Object top = view.peek();                   // a read gives an Object
        System.out.println("top of the bin: " + top);

        // Wrong line. Remove the slashes, predict the error, and run.
        // Apple apple = view.peek();
    }
}

package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The Java twin of CaptureDemo.kt: a generic helper gives a name to the type behind the wildcard. */
public class CaptureDemoJava {

    static <T> void swap(List<T> list, int i, int j) {
        T keep = list.get(i);
        list.set(i, list.get(j));
        list.set(j, keep);
    }

    public static void main(String[] args) {
        List<Apple> apples = new ArrayList<>(List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
        List<? extends Fruit> view = apples;
        swap(view, 0, 1);                      // javac captures the type behind the ?
        System.out.println("after swap: " + apples);
        // view.set(0, view.get(1));           // wrong line

        String[] names = {"Gala", "Fuji"};
        try {
            Arrays.fill(names, 42);            // fill(Object[] a, Object val): it compiles
        } catch (ArrayStoreException e) {
            System.out.println("ArrayStoreException: " + e.getMessage());
        }
    }
}

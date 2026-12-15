package workbench.generics.l06.demo;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of UnpackDemo.kt. Producer extends, consumer super. */
public class UnpackDemoJava {

    /** The first draft: two plain types. */
    static int unpackPlain(List<Apple> delivery, List<Apple> floor) {
        int grams = 0;
        for (Apple a : delivery) {
            floor.add(a);
            grams += a.getGrams();
        }
        delivery.clear();
        return grams;
    }

    /** delivery gives apples, and floor takes them. */
    static int unpack(List<? extends Apple> delivery, List<? super Apple> floor) {
        int grams = 0;
        for (Apple a : delivery) {    // take out: a is an Apple
            floor.add(a);             // put in: the floor takes an Apple
            grams += a.getGrams();
        }
        delivery.clear();             // clear takes no T, so the view allows it
        return grams;
    }

    public static void main(String[] args) {
        List<Apple> delivery = new ArrayList<>(List.of(new Apple("Gala", 180), new Apple("Fuji", 150)));
        List<Fruit> floor = new ArrayList<>(List.of(new Lemon("Eureka", 120)));

        // Wrong line. Remove the slashes, predict the error, and run.
        // unpackPlain(delivery, floor);

        System.out.println("unpacked " + unpack(delivery, floor) + " g");
        System.out.println("floor = " + floor + ", delivery = " + delivery);
    }
}

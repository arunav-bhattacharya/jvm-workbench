package workbench.generics.l08.demo;

import java.util.List;

/** The Java twin of ForwardDemo.kt. In Java, each method in the chain takes the Class object and gives it on. */
public class ForwardDemoJava {

    static <T> long countOf(List<?> items, Class<T> type) {
        return items.stream().filter(x -> ReifiedDemoJava.isA(x, type)).count();
    }

    public static void main(String[] args) {
        List<Object> delivery = List.of(new Apple("Gala", 180), "a paper bag", new Lemon("Eureka", 120), new Apple("Fuji", 150));
        System.out.println("countOf(delivery, Apple.class) = " + countOf(delivery, Apple.class));
        System.out.println("countOf(delivery, Lemon.class) = " + countOf(delivery, Lemon.class));
    }

    // Wrong line. Remove the slashes, predict the error, and run.
    // static <T> long countPlain(List<?> items) { return countOf(items, T.class); }
}

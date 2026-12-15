package workbench.generics.l04.demo;

import java.util.ArrayDeque;
import java.util.List;

/**
 * Java twin of MachineDemo.kt. Java has no `out` on a declaration, so the class can keep a method that
 * takes a T. The rule shows at the use: through a `? extends` view, javac refuses that method.
 * Fruit, Apple and Lemon are the Kotlin types of ProducerDemo.kt.
 */
public class MachineDemoJava {

    static class Machine<T> {
        private final ArrayDeque<T> queue;
        private T last;

        Machine(List<T> items) { queue = new ArrayDeque<>(items); }

        T lastServed() { return last; }
        boolean isEmpty() { return queue.isEmpty(); }
        T next() { last = queue.removeFirst(); return last; }
        T nextOrElse(T fallback) { return queue.isEmpty() ? fallback : next(); }   // allowed in the declaration
    }

    /** A method with a T of its own: the machine gives a subtype of T, and the fallback is a T. */
    static <T> T nextOr(Machine<? extends T> machine, T fallback) {
        return machine.isEmpty() ? fallback : machine.next();
    }

    public static void main(String[] args) {
        Machine<Apple> apples = new Machine<>(List.of(new Apple("Gala", 180)));
        Machine<? extends Fruit> fruit = apples;            // the view of Java: some subtype of Fruit
        System.out.println("next: " + fruit.next().getName() + ", last served: " + fruit.lastServed().getName());
        System.out.println("nextOr on the empty machine: " + MachineDemoJava.<Fruit>nextOr(fruit, new Lemon("Eureka", 120)).getName());
        System.out.println("the apple machine is empty: " + apples.isEmpty());

        // Wrong moves. Remove the slashes of ONE line at a time, predict the error, then run.
        // Machine<Fruit> plain = apples;
        // fruit.nextOrElse(new Lemon("Eureka", 120));
    }
}

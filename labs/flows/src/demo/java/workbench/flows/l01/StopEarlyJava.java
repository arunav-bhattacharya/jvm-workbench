// Java equivalent of StopEarly.kt: the hand-written push flow. The diner wants two of four dishes,
// and the only way to stop the cook is an exception that goes back through emit.
package workbench.flows.l01;

import java.util.List;

public class StopEarlyJava {
    interface ToyCollector<T> {
        void emit(T value);
    }

    interface ToyFlow<T> {
        void collect(ToyCollector<T> collector);
    }

    static class DinerIsFull extends RuntimeException {
        DinerIsFull() { super("no more dishes"); }
    }

    static int eaten = 0;

    public static void main(String[] args) {
        List<String> card = List.of("soup", "salad", "roast", "cake");

        System.out.println("=== the toy flow: the collector throws after dish 2");
        ToyFlow<String> dinner = collector -> {
            try {
                for (String dish : card) {
                    System.out.println("cook    " + dish);
                    collector.emit(dish);
                    System.out.println("emit(" + dish + ") returned");
                }
            } finally {
                System.out.println("cook    finally: the stove is off");
            }
        };
        try {
            dinner.collect(dish -> {
                System.out.println("eat     " + dish);
                if (++eaten == 2) throw new DinerIsFull();
            });
            System.out.println("collect returned");
        } catch (DinerIsFull e) {
            System.out.println("collect threw " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }

        System.out.println("=== java.util.stream with limit(2)");
        card.stream()
            .peek(dish -> System.out.println("cook    " + dish))
            .limit(2)
            .forEach(dish -> System.out.println("eat     " + dish));
        System.out.println("forEach returned");
    }
}

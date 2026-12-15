package workbench.generics.l11.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** Java twin of CastListenerDemo.kt. */
public class CastListenerDemoJava {

    static final class CastBells {
        private final List<Consumer<Fruit>> listeners = new ArrayList<>();

        @SuppressWarnings("unchecked")
        <E extends Fruit> void listen(Consumer<E> listener) {
            listeners.add((Consumer<Fruit>) listener);     // the cast checks nothing
        }

        void ring(Fruit item) { listeners.forEach(l -> l.accept(item)); }
    }

    public static void main(String[] args) {
        CastBells bells = new CastBells();
        bells.<Apple>listen(a -> System.out.println("sign for " + a.getName()));
        System.out.println("the listener is on the board");

        bells.ring(new Apple("Gala", 180));
        try {
            bells.ring(new Lemon("Eureka", 120));          // the error comes here, not at the cast
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage().split(" \\(")[0]);
        }
    }
}

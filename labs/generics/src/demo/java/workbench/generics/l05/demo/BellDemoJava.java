package workbench.generics.l05.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** The Java twin of BellDemo.kt. The listener is a consumer of E, so the parameter is Consumer<? super E>. */
public class BellDemoJava {

    static final class DeliveryBell<E> {
        private final List<Consumer<? super E>> listeners = new ArrayList<>();

        void listen(Consumer<? super E> listener) {
            listeners.add(listener);
        }

        /** The first draft: a listener of E only. */
        void listenStrict(Consumer<E> listener) {
            listeners.add(listener);
        }

        int ring(E item) {
            for (Consumer<? super E> l : listeners) l.accept(item);
            return listeners.size();
        }
    }

    static final Consumer<Apple> APPLE_SIGN = a -> System.out.println("sign: " + a.getName() + ", " + a.getGrams() + " g");
    static final Consumer<Fruit> STOCK_COUNT = f -> System.out.println("stock: " + f.getName());

    public static void main(String[] args) {
        DeliveryBell<Apple> apples = new DeliveryBell<>();
        apples.listen(APPLE_SIGN);
        apples.listen(STOCK_COUNT);             // correct, because the parameter has ? super E
        System.out.println("listeners called: " + apples.ring(new Apple("Gala", 180)));

        DeliveryBell<Fruit> allFruit = new DeliveryBell<>();
        allFruit.listen(STOCK_COUNT);
        System.out.println("listeners called: " + allFruit.ring(new Lemon("Eureka", 120)));

        // The Kotlin bell of BellDemo.kt, from Java. Its parameter is a Function1<? super E, Unit>.
        workbench.generics.l05.demo.DeliveryBell<Apple> kotlinBell = new workbench.generics.l05.demo.DeliveryBell<>();
        kotlinBell.listen(a -> {
            System.out.println("from Java: " + a.getName());
            return kotlin.Unit.INSTANCE;
        });
        System.out.println("listeners called: " + kotlinBell.ring(new Apple("Fuji", 150)));

        // Wrong line 1. Remove the slashes, predict the error, and run.
        // apples.listenStrict(STOCK_COUNT);

        // Wrong line 2. Remove the slashes, predict the error, and run.
        // allFruit.listen(APPLE_SIGN);

        // Wrong line 3. Remove the slashes, predict the error, and run.
        // kotlinBell.listen(a -> System.out.println(a.getName()));
    }
}

package workbench.patterns.l08;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/** A listener runs on the thread that publishes, so a slow listener makes each order slow. */
public class SlowListenerDemo {
    static final class Bus {
        private final List<Consumer<String>> listeners = new CopyOnWriteArrayList<>();
        void subscribe(Consumer<String> listener) { listeners.add(listener); }
        void publish(String event) {
            for (Consumer<String> l : listeners) l.accept(event);
        }
    }

    static void mail(String item) {                               // the mail server needs 300 ms
        try { Thread.sleep(300); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    static void measure(String name, Bus bus) {
        bus.publish("warm-up");
        long start = System.nanoTime();
        bus.publish("rye bread");
        System.out.printf("%-30s %6.2f ms for one order%n", name, (System.nanoTime() - start) / 1e6);
    }

    public static void main(String[] args) {
        Bus fast = new Bus();
        fast.subscribe(item -> {});
        measure("a fast listener", fast);

        Bus slow = new Bus();
        slow.subscribe(SlowListenerDemo::mail);
        measure("the email as a listener", slow);

        try (ExecutorService mailer = Executors.newVirtualThreadPerTaskExecutor()) {
            Bus handOff = new Bus();
            handOff.subscribe(item -> mailer.submit(() -> mail(item)));
            measure("the email on its own thread", handOff);
        }                                                         // close() waits for the two emails
    }
}

// Java equivalent of ProbeBridge.kt with Reactor: Flux.create gives the listener a sink, and
// sink.onDispose runs the cleanup when the subscriber stops. Reactor does not check that you set a
// cleanup: with no onDispose the readings arrive, and the listener stays.
package workbench.coroutines.l09;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;
import reactor.core.publisher.Flux;

public class ProbeBridgeJava {
    /** An oven probe with a listener API. Its own thread calls each listener with a new reading, each 50 ms. */
    static class TickProbe {
        final List<Consumer<Integer>> listeners = new CopyOnWriteArrayList<>();

        /** Adds a listener, and returns the action that removes it. */
        Runnable register(Consumer<Integer> listener) {
            listeners.add(listener);
            return () -> listeners.remove(listener);
        }

        TickProbe() {
            Thread.ofPlatform().daemon().name("probe").start(() -> {
                int celsius = 50;
                while (true) {
                    try { Thread.sleep(50); } catch (InterruptedException e) { return; }
                    celsius += 4;
                    for (Consumer<Integer> listener : listeners) listener.accept(celsius);
                }
            });
        }
    }

    /** Correct: onDispose removes the listener when the subscriber stops. */
    static Flux<String> readings(TickProbe probe) {
        return Flux.create(sink -> {
            Runnable unregister = probe.register(celsius -> sink.next(celsius + " C from the thread " + Thread.currentThread().getName()));
            sink.onDispose(unregister::run);
        });
    }

    /** Wrong: nothing removes the listener. */
    static Flux<String> readingsWithNoOnDispose(TickProbe probe) {
        return Flux.create(sink -> probe.register(celsius -> sink.next(celsius + " C from the thread " + Thread.currentThread().getName())));
    }

    public static void main(String[] args) {
        TickProbe probe = new TickProbe();
        System.out.println("with onDispose:");
        readings(probe).take(3).collectList().block().forEach(r -> System.out.println("  " + r));
        System.out.println("  listeners left: " + probe.listeners.size());

        System.out.println("with no onDispose:");
        readingsWithNoOnDispose(probe).take(3).collectList().block().forEach(r -> System.out.println("  " + r));
        System.out.println("  listeners left: " + probe.listeners.size());
    }
}

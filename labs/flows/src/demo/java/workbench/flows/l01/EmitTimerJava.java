// Java equivalent of EmitTimer.kt: a timer around emit, with Thread.sleep in real time.
// The cook needs 100 ms for each dish, the helper 50 ms for the sauce, and the diner 300 ms to eat.
package workbench.flows.l01;

import java.util.function.BiConsumer;
import java.util.function.Function;

public class EmitTimerJava {
    interface ToyCollector<T> {
        void emit(T value);
    }

    interface ToyFlow<T> {
        void collect(ToyCollector<T> collector);

        default <R> ToyFlow<R> map(Function<T, R> transform) {
            return downstream -> this.collect(value -> downstream.emit(transform.apply(value)));
        }

        /** An operator with the form of map: it measures the time of the emit call below it. */
        default ToyFlow<T> timeDownstream(BiConsumer<T, Long> record) {
            return downstream -> this.collect(value -> {
                long start = System.nanoTime();                                 // 1. start the clock
                downstream.emit(value);                                         // 2. each operator below, and the collector
                record.accept(value, (System.nanoTime() - start) / 1_000_000);  // 3. stop it, in ms
            });
        }
    }

    static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    static String sauce(String dish) { sleep(50); return dish; }

    public static void main(String[] args) {
        ToyFlow<String> cook = collector -> {
            for (int i = 1; i <= 3; i++) { sleep(100); collector.emit("dish-" + i); }
        };
        BiConsumer<String, Long> log = (dish, ms) -> System.out.println("  emit(" + dish + ") took " + ms + " ms");

        System.out.println("=== the timer is directly above the diner");
        cook.map(EmitTimerJava::sauce).timeDownstream(log).collect(dish -> sleep(300));

        System.out.println("=== the timer is above the helper with the sauce");
        cook.timeDownstream(log).map(EmitTimerJava::sauce).collect(dish -> sleep(300));
    }
}

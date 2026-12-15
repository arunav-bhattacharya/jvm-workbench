// Java equivalent of OperatorChain.kt: the hand-written push flow with map and filter.
// Each operator is a collector that calls the next collector, so each one adds frames to one stack.
package workbench.flows.l01;

import java.util.function.Function;
import java.util.function.Predicate;

public class OperatorChainJava {
    interface ToyCollector<T> {
        void emit(T value);
    }

    interface ToyFlow<T> {
        void collect(ToyCollector<T> collector);

        // map is a collector wrapped in a collector
        default <R> ToyFlow<R> map(Function<T, R> transform) {
            return downstream -> this.collect(value -> downstream.emit(transform.apply(value)));
        }

        // filter is map with an if around the emit
        default ToyFlow<T> filter(Predicate<T> predicate) {
            return downstream -> this.collect(value -> { if (predicate.test(value)) downstream.emit(value); });
        }
    }

    /** The number of frames on the stack of this thread, down to main. */
    static int stackHeight() {
        return Thread.currentThread().getStackTrace().length - 2;   // not getStackTrace and not stackHeight
    }

    static int before = 0;

    public static void main(String[] args) {
        System.out.println("=== the toy flow: map, then filter");
        ToyFlow<Integer> cook = collector -> {
            for (int id = 1; id <= 3; id++) {
                System.out.println("cook    emit(" + id + ")");
                collector.emit(id);
                System.out.println("cook    emit(" + id + ") returned");
            }
        };
        cook.map(id -> { System.out.println("  map     " + id + " -> " + id * 100); return id * 100; })
            .filter(v -> { System.out.println("  filter  " + v); return v != 200; })
            .collect(v -> System.out.println("    diner   got " + v));

        System.out.println("=== the toy flow: the stack of the diner grows with each map");
        for (int maps = 0; maps <= 3; maps++) {
            ToyFlow<Integer> dinner = collector -> collector.emit(1);
            for (int i = 0; i < maps; i++) dinner = dinner.map(v -> v + 1);
            int n = maps;
            dinner.collect(v -> {
                int height = stackHeight();
                System.out.println("  " + n + " map: got " + v + ", " + height + " frames" + (n > 0 ? ", " + (height - before) + " more" : ""));
                before = height;
            });
        }
    }
}

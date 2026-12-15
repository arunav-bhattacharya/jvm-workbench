// Java equivalent of ThreeChecks.kt: Java has no SafeCollector, so this is a checker written by hand
// for the push flow of the lesson "A flow from scratch". It makes the same three checks before each emit:
// is the thread interrupted, did an earlier emit throw, and is it the thread that called collect.
package workbench.flows.l02;

public class ThreeChecksJava {
    interface ToyCollector<T> {
        void emit(T value);
    }

    static final class CheckedCollector<T> implements ToyCollector<T> {
        private final ToyCollector<T> downstream;
        private final Thread collectThread = Thread.currentThread();
        private RuntimeException downstreamFailure;

        CheckedCollector(ToyCollector<T> downstream) { this.downstream = downstream; }

        @Override public void emit(T value) {
            if (Thread.currentThread().isInterrupted())                       // 1. as ensureActive()
                throw new IllegalStateException("the collector was interrupted");
            if (downstreamFailure != null)                                    // 2. an earlier emit threw
                throw new IllegalStateException("an earlier emit threw " + downstreamFailure + ", but then '" + value + "' was emitted");
            if (Thread.currentThread() != collectThread)                      // 3. a different thread
                throw new IllegalStateException("collected on " + collectThread.getName() + ", but emitted on " + Thread.currentThread().getName());
            try {
                downstream.emit(value);
            } catch (RuntimeException e) {
                downstreamFailure = e;                                        // the next emit is refused
                throw e;
            }
        }
    }

    public static void main(String[] args) throws InterruptedException {
        System.out.println("=== check 1: the collector is interrupted");
        Thread diner = new Thread(() -> {
            ToyCollector<String> checked = new CheckedCollector<>(dish -> {
                System.out.println("  eat " + dish);
                Thread.currentThread().interrupt();                           // the diner leaves
            });
            checked.emit("soup");
            try { checked.emit("salad"); } catch (IllegalStateException e) { System.out.println("  emit(salad) threw " + e.getMessage()); }
        }, "diner");
        diner.start();
        diner.join();

        System.out.println("=== check 2: an earlier emit threw");
        ToyCollector<String> salty = new CheckedCollector<>(dish -> {
            if (dish.equals("soup")) throw new IllegalArgumentException("too salty: " + dish);
        });
        try { salty.emit("soup"); } catch (IllegalArgumentException e) { System.out.println("  caught " + e); }
        try { salty.emit("salad"); } catch (IllegalStateException e) { System.out.println("  emit(salad) threw " + e.getMessage()); }

        System.out.println("=== check 3: the thread of emit is not the thread of collect");
        ToyCollector<String> table = new CheckedCollector<>(dish -> System.out.println("  eat " + dish + " on thread " + Thread.currentThread().getName()));
        table.emit("soup");
        Thread tasting = new Thread(() -> {
            try { table.emit("salad"); } catch (IllegalStateException e) { System.out.println("  emit(salad) threw " + e.getMessage()); }
        }, "tasting");
        tasting.start();
        tasting.join();

        System.out.println("=== the order: an earlier emit threw, and the next emit is on a different thread");
        Thread tasting2 = new Thread(() -> {
            try { salty.emit("roast"); } catch (IllegalStateException e) { System.out.println("  emit(roast) threw " + e.getMessage()); }
        }, "tasting");
        tasting2.start();
        tasting2.join();
    }
}

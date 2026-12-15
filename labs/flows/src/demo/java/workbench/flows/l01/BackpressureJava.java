// Java equivalent of Backpressure.kt: the hand-written push flow with Thread.sleep in real time.
// The cook needs 100 ms per dish, the diner 300 ms to eat it. Here the thread is
// blocked during both sleeps; in Kotlin's delay it would be free for other coroutines.
// Other times: -Pargs='100 50' is a cook of 100 ms and a diner of 50 ms. A third number is the number of dishes.
package workbench.flows.l01;

public class BackpressureJava {
    interface ToyCollector<T> {
        void emit(T value);
    }

    interface ToyFlow<T> {
        void collect(ToyCollector<T> collector);
    }

    static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }

    public static void main(String[] args) {
        long cook = args.length > 0 ? Long.parseLong(args[0]) : 100;
        long diner = args.length > 1 ? Long.parseLong(args[1]) : 300;
        int count = args.length > 2 ? Integer.parseInt(args[2]) : 3;
        System.out.printf("cook %d ms for each dish, diner %d ms for each dish, %d dishes%n", cook, diner, count);
        long t0 = System.currentTimeMillis();
        ToyFlow<Integer> dishes = collector -> {
            for (int id = 1; id <= count; id++) {
                sleep(cook);
                System.out.printf("  t=%4d emit %d%n", System.currentTimeMillis() - t0, id);
                collector.emit(id);
            }
        };
        dishes.collect(id -> {
            sleep(diner);
            System.out.printf("  t=%4d eaten  %d%n", System.currentTimeMillis() - t0, id);
        });
        System.out.printf("  total %d ms (real time, so a little more than %d)%n", System.currentTimeMillis() - t0, count * (cook + diner));
    }
}

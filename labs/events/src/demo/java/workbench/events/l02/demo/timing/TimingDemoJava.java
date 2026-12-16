package workbench.events.l02.demo.timing;

import java.util.List;

public class TimingDemoJava {
    record ParcelDelivered(String parcelId, long grams) {}

    @FunctionalInterface interface Handler<E> { void handle(E event); }

    static long clock = 0;                                   // a test clock in ms: no real wait
    static void work(long ms) { clock += ms; }

    /** Around one handler: the same interface, plus the time. */
    static <E> Handler<E> timed(Handler<E> inner, String name) {
        return event -> {
            long start = clock;
            try { inner.handle(event); } finally { System.out.printf("  %-10s %3d ms%n", name, clock - start); }
        };
    }

    /** Around the delivery: one time for all handlers of the event. */
    static void timedDelivery(List<Handler<ParcelDelivered>> handlers, ParcelDelivered event) {
        long start = clock;
        for (Handler<ParcelDelivered> h : handlers) h.handle(event);     // one after another, on the thread of the publisher
        System.out.printf("  %-10s %3d ms%n", "publish", clock - start);
    }

    /** The load board needs 2 ms, and the text message needs 300 ms. Who is slow? */
    public static void main(String[] args) {
        Handler<ParcelDelivered> load = e -> work(2);
        Handler<ParcelDelivered> texts = e -> work(300);
        ParcelDelivered delivery = new ParcelDelivered("PP-7781", 2_500);
        System.out.println("a link of the chain:");
        timedDelivery(List.of(load, texts), delivery);
        System.out.println("a wrapper around each handler:");
        timedDelivery(List.of(timed(load, "load"), timed(texts, "texts")), delivery);
    }
}

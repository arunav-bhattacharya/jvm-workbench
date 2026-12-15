// Java equivalent of EmitWaits.kt: a synchronous Reactor Flux gives one item to the subscriber and
// gets control back when the subscriber is done. The subscriber weighs each item for 100 ms.
// Pass "take" to stop after two items.
package workbench.coroutines.l07;

import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.publisher.Flux;

public class EmitWaitsJava {
    public static void main(String[] args) {
        long t0 = System.nanoTime();
        AtomicInteger made = new AtomicInteger();
        List<String> items = List.of("apples", "bananas", "cherries");
        Flux<String> fruit = Flux.generate(() -> 0, (i, sink) -> {
            if (i > 0) System.out.printf("%4d ms  the subscriber is done with %s%n", ms(t0), items.get(i - 1));
            if (i == items.size()) {
                System.out.printf("%4d ms  the producer reached its end%n", ms(t0));
                sink.complete();
                return i;
            }
            made.incrementAndGet();
            System.out.printf("%4d ms  next %s%n", ms(t0), items.get(i));
            sink.next(items.get(i));   // the subscriber gets the item when this callback returns
            return i + 1;
        });
        Flux<String> flux = args.length > 0 && args[0].equals("take") ? fruit.take(2) : fruit;
        flux.subscribe(item -> {
            try { Thread.sleep(100); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }   // weigh the item
            System.out.printf("%4d ms    consumed %s%n", ms(t0), item);
        });
        System.out.printf("the producer made %d of 3 items%n", made.get());
    }

    static long ms(long t0) { return (System.nanoTime() - t0) / 1_000_000; }
}

package workbench.reactive.l07;

import org.reactivestreams.Subscription;
import reactor.core.Disposable;
import reactor.core.Scannable;
import reactor.core.publisher.BaseSubscriber;
import reactor.core.publisher.Flux;
import reactor.core.publisher.FluxSink;
import reactor.core.scheduler.Schedulers;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;

/** A buffer with no size does not slow the source. The items that the subscriber did not take wait in memory. */
public class BacklogDemo {
    public static void main(String[] args) throws InterruptedException {
        System.out.println("1. onBackpressureBuffer() between the thermometer and the screen");
        AtomicLong sent = new AtomicLong();
        AtomicLong shown = new AtomicLong();
        Disposable screen = Flux.interval(Duration.ofMillis(1))             // one reading each millisecond
                .doOnNext(reading -> sent.incrementAndGet())
                .onBackpressureBuffer()                                      // no size: it keeps each reading
                .publishOn(Schedulers.single(), 1)                           // the screen asks for one reading at a time
                .subscribe(reading -> {
                    sleep(10);                                               // and needs 10 ms to draw it
                    shown.incrementAndGet();
                });
        for (int i = 1; i <= 5; i++) {
            Thread.sleep(100);
            long s = sent.get();
            long d = shown.get();
            System.out.printf("  after %d ms: %3d readings sent, %2d shown, %3d wait in memory%n", i * 100, s, d, s - d);
        }
        screen.dispose();

        System.out.println("2. Flux.create: a callback pushes 1,000,000 orders, and the subscriber asked for 10");
        push("no strategy", null);
        push("LATEST", FluxSink.OverflowStrategy.LATEST);
        push("DROP", FluxSink.OverflowStrategy.DROP);
        push("ERROR", FluxSink.OverflowStrategy.ERROR);
    }

    static void push(String name, FluxSink.OverflowStrategy strategy) {
        Consumer<FluxSink<Integer>> website = sink -> {                     // a callback source: it does not look at requests
            for (int order = 1; order <= 1_000_000; order++) {
                sink.next(order);
            }
        };
        Flux<Integer> orders = strategy == null ? Flux.create(website) : Flux.create(website, strategy);

        AtomicInteger arrived = new AtomicInteger();
        AtomicReference<String> error = new AtomicReference<>("no error");
        AtomicReference<Subscription> subscription = new AtomicReference<>();
        orders.subscribe(new BaseSubscriber<Integer>() {
            @Override
            protected void hookOnSubscribe(Subscription s) {
                subscription.set(s);
                request(10);
            }

            @Override
            protected void hookOnNext(Integer order) {
                arrived.incrementAndGet();
            }

            @Override
            protected void hookOnError(Throwable e) {
                error.set("error: " + e.getMessage());
            }
        });
        Integer waiting = Scannable.from(subscription.get()).scan(Scannable.Attr.BUFFERED);
        System.out.printf("  %-12s %2d orders arrived, %6d wait in memory, %s%n", name, arrived.get(), waiting, error.get());
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}

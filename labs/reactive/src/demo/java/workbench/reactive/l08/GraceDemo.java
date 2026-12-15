package workbench.reactive.l08;

import reactor.core.Disposable;
import reactor.core.publisher.Flux;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;

/** Screen A leaves, and screen B arrives 100 ms later. Does the oven get a second connection? */
public class GraceDemo {
    static final AtomicInteger connections = new AtomicInteger();

    // a cold feed with no end: one reading each 100 ms, from 200
    static Flux<String> thermometer() {
        return Flux.interval(Duration.ofMillis(100))
                .map(i -> "" + (200 + i))
                .doOnSubscribe(s -> connections.incrementAndGet());
    }

    // one connection, the newest reading for a late screen, and 5 seconds of grace after the last screen left
    static Flux<String> shared(Flux<String> thermometer) {
        return thermometer
                .replay(1)
                .refCount(1, Duration.ofSeconds(5));
    }

    static void run(String title, Flux<String> feed) throws InterruptedException {
        connections.set(0);
        List<String> a = new CopyOnWriteArrayList<>();
        List<String> b = new CopyOnWriteArrayList<>();
        Disposable first = feed.subscribe(a::add);
        Thread.sleep(250);
        first.dispose();                                      // the only screen leaves
        Thread.sleep(100);
        Disposable second = feed.subscribe(b::add);
        Thread.sleep(220);
        second.dispose();
        System.out.printf("%-34s connections=%d%n     A=%s%n     B=%s%n", title, connections.get(), a, b);
    }

    public static void main(String[] args) throws InterruptedException {
        run("1. replay(1).refCount()", thermometer().replay(1).refCount());
        run("2. replay(1).refCount(1, 5 s)", shared(thermometer()));
    }
}

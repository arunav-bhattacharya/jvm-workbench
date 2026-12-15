package workbench.reactive.l07;

import reactor.core.publisher.Flux;
import reactor.core.scheduler.Schedulers;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Function;

/** A thermometer that cannot slow down (one reading each millisecond), and a screen that needs 10 ms for each reading. */
public class OverflowDemo {
    static void run(String title, Function<Flux<Long>, Flux<Long>> strategy) {
        AtomicLong produced = new AtomicLong();
        List<Long> seen = new CopyOnWriteArrayList<>();
        String error = null;
        try {
            strategy.apply(Flux.interval(Duration.ofMillis(1)).doOnNext(produced::set))
                    .publishOn(Schedulers.single(), 1)          // the screen asks for one reading at a time
                    .doOnNext(reading -> sleep(10))                // and needs 10 ms to draw it
                    .take(20)
                    .doOnNext(seen::add)
                    .blockLast();
        } catch (RuntimeException e) {
            error = e.getMessage();
        }
        System.out.printf("%-28s thermometer at reading %3d, screen got %s%n", title, produced.get(), seen);
        if (error != null) {
            System.out.printf("%30sthen the error: %s%n", "", error);
        }
    }

    static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public static void main(String[] args) {
        run("1. no operator", f -> f);
        run("2. onBackpressureBuffer(10)", f -> f.onBackpressureBuffer(10));
        AtomicInteger dropped = new AtomicInteger();
        run("3. onBackpressureDrop", f -> f.onBackpressureDrop(reading -> dropped.incrementAndGet()));
        System.out.printf("%30s(%d readings dropped)%n", "", dropped.get());
        run("4. onBackpressureLatest", Flux::onBackpressureLatest);
        run("5. onBackpressureError", Flux::onBackpressureError);
    }
}

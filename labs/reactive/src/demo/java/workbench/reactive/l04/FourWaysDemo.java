package workbench.reactive.l04;

import reactor.core.publisher.Flux;

import java.time.Duration;
import java.util.List;

/** The same two order sources through four operators. Count the items that come out. */
public class FourWaysDemo {
    static Flux<String> counter() {                 // c0, c1, c2 after 30, 60 and 90 ms
        return Flux.interval(Duration.ofMillis(30)).map(i -> "c" + i).take(3);
    }

    static Flux<String> web() {                     // w0, w1, w2 after 40, 80 and 120 ms
        return Flux.interval(Duration.ofMillis(40)).map(i -> "w" + i).take(3);
    }

    public static void main(String[] args) {
        Flux.interval(Duration.ofMillis(1)).take(2).blockLast();   // warm up, so the times are fair
        show("merge        ", Flux.merge(counter(), web()));
        show("concat       ", Flux.concat(counter(), web()));
        show("zip          ", Flux.zip(counter(), web(), (c, w) -> c + "+" + w));
        show("combineLatest", Flux.combineLatest(counter(), web(), (c, w) -> c + "+" + w));
    }

    static void show(String name, Flux<String> joined) {
        long t0 = System.nanoTime();
        List<String> out = joined.collectList().block();
        System.out.printf("%s %d items in %3d ms: %s%n", name, out.size(), (System.nanoTime() - t0) / 1_000_000, out);
    }
}

package workbench.flows.l05;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;

// Closest Java equivalent: Reactor's combineLatest in front of an oven-door screen that needs 100 ms
// per update and asks for one at a time. Real time: the printed times change from run to run.
public class SlowBoardJava {
    static long t0;

    static void log(String msg) {
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.printf("%5d ms  %s%n", ms, msg);
    }

    static Flux<String> board() {
        Flux<Long> ticks = Flux.interval(Duration.ofMillis(10)).map(i -> i + 1).take(10);
        return Flux.combineLatest(ticks, Flux.just(180), (i, d) -> i + "/" + d);
    }

    public static void main(String[] args) {
        board().then().block();      // warm up, output ignored
        System.out.println("== Flux.combineLatest, slow subscriber");
        t0 = System.nanoTime();
        board().concatMap(v -> Mono.delay(Duration.ofMillis(100)).thenReturn(v), 1)
                .doOnNext(v -> log("-> " + v))
                .blockLast();
        log("done");
        System.out.println("== Flux.combineLatest of two sources that never wait");
        System.out.println("        " + Flux.combineLatest(Flux.just("a0", "a1", "a2"), Flux.just("b0", "b1", "b2"), (a, b) -> a + b)
                .collectList().block());
    }
}

package workbench.flows.l04;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.List;
import java.util.function.UnaryOperator;

// Java equivalent with Reactor: three readings, one each 100 ms, and a drawing of 300 ms.
// Real time, so the times change by some milliseconds.
public class PipelinesJava {

    static Mono<Integer> draw(int reading) { return Mono.delay(Duration.ofMillis(300)).thenReturn(reading); }

    static void pipeline(String label, UnaryOperator<Flux<Integer>> chain, boolean print) {
        long t0 = System.nanoTime();
        List<Integer> shown = chain.apply(Flux.range(1, 3).delayElements(Duration.ofMillis(100))).collectList().block();
        long ms = (System.nanoTime() - t0) / 1_000_000;
        if (print) System.out.printf("%-46s showed %-10s done at %4d ms%n", label, shown, ms);
    }

    public static void main(String[] args) {
        pipeline("", f -> f.concatMap(PipelinesJava::draw), false);          // a first run with no output loads the classes
        pipeline("concatMap(draw)", f -> f.concatMap(PipelinesJava::draw), true);
        pipeline("onBackpressureLatest().concatMap(draw, 1)", f -> f.onBackpressureLatest().concatMap(PipelinesJava::draw, 1), true);
        pipeline("onBackpressureLatest().concatMap(draw, 0)", f -> f.onBackpressureLatest().concatMap(PipelinesJava::draw, 0), true);
        pipeline("switchMap(draw)", f -> f.switchMap(PipelinesJava::draw), true);
    }
}

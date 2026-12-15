// Java equivalent of FlowBackpressure.kt with Reactor: concatMap with prefetch 0 (ask for the
// next reading only when the screen has drawn the last one) is close to a plain flow,
// onBackpressureBuffer to buffer(), onBackpressureLatest to conflate(), and switchMap to
// collectLatest (a new reading cancels the work on the previous one).
package workbench.coroutines.l09;

import java.time.Duration;
import java.util.function.Function;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

public class FlowBackpressureJava {
    /** Three readings from the oven probe, 100 ms apart, produced only when asked for (like a cold flow). */
    static Flux<Integer> readings() {
        return Flux.range(1, 3).concatMap(i -> Mono.just(i).delayElement(Duration.ofMillis(100)), 1);
    }

    /** The time to draw one reading on the screen of the fridge: 300 ms, or the number of the argument. */
    static long drawMs = 300;

    static Mono<Integer> draw(int i) {
        return Mono.just(i).delayElement(Duration.ofMillis(drawMs)).doOnNext(x -> System.out.print(x + " "));
    }

    static void time(String label, Function<Flux<Integer>, Flux<Integer>> pipeline) {
        long t0 = System.nanoTime();
        pipeline.apply(readings()).blockLast();
        System.out.printf(" %-26s %d ms%n", label, (System.nanoTime() - t0) / 1_000_000);
    }

    public static void main(String[] args) {
        if (args.length > 0) drawMs = Long.parseLong(args[0]);
        time("concatMap, prefetch 0:", f -> f.concatMap(FlowBackpressureJava::draw, 0));
        time("onBackpressureBuffer:", f -> f.onBackpressureBuffer().concatMap(FlowBackpressureJava::draw, 0));
        time("onBackpressureLatest:", f -> f.onBackpressureLatest().concatMap(FlowBackpressureJava::draw, 0));
        time("switchMap:", f -> f.switchMap(FlowBackpressureJava::draw));
    }
}

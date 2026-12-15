package workbench.flows.l07;

import java.io.IOException;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.Disposable;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

// Java equivalent: Reactor sends the error of a shared source to each subscriber. A source that is shared again
// for each call stays connected here too. Real time, ten times faster than the Kotlin demo.
public class SharingTrapsJava {

    public static void main(String[] args) throws InterruptedException {
        System.out.println("== B: the source fails after two readings");
        List<String> got = Collections.synchronizedList(new ArrayList<>());
        Flux<Integer> readings = Flux.concat(Flux.just(100).delayElements(Duration.ofMillis(20)), Flux.just(101),
                        Mono.<Integer>error(new IOException("thermometer lost")))
                .replay(1).refCount(2);
        for (String screen : List.of("A", "B")) {
            readings.subscribe(v -> got.add(screen + " " + v),
                    e -> got.add(screen + " heard " + e.getClass().getSimpleName()));
        }
        Thread.sleep(200);
        System.out.println("  " + got.stream().sorted().toList());

        System.out.println("== C: 50 calls that each take one reading");
        for (boolean oneField : new boolean[] {false, true}) {
            AtomicInteger reads = new AtomicInteger();
            AtomicInteger connected = new AtomicInteger();
            List<Disposable> connections = new ArrayList<>();
            Flux<Integer> thermometer = Flux.interval(Duration.ZERO, Duration.ofMillis(100))
                    .map(i -> { reads.incrementAndGet(); return 180; })
                    .doOnSubscribe(s -> connected.incrementAndGet())
                    .doOnCancel(connected::decrementAndGet);
            Flux<Integer> field = oneField ? thermometer.replay(1).autoConnect(0, connections::add) : null;
            for (int i = 0; i < 50; i++) {
                Flux<Integer> shared = oneField ? field : thermometer.replay(1).autoConnect(0, connections::add);
                shared.blockFirst();
            }
            Thread.sleep(950);
            System.out.println("  " + (oneField ? "shared one time, in a field" : "shared again in each call")
                    + ": open connections=" + connected.get() + ", reads=" + reads.get());
            connections.forEach(Disposable::dispose);
        }
    }
}

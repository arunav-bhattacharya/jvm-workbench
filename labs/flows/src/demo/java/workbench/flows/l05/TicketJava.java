package workbench.flows.l05;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;

// Java equivalent of the worked example, with Reactor. Real time: the printed times change from run to run.
public class TicketJava {
    static final Map<String, Long> MS = Map.of("soup", 300L, "salad", 100L, "roast", 200L);
    static final AtomicInteger on = new AtomicInteger();
    static final AtomicInteger most = new AtomicInteger();
    static final List<String> ends = Collections.synchronizedList(new ArrayList<>());
    static long t0;

    static long now() { return (System.nanoTime() - t0) / 1_000_000; }

    static class BurntDish extends RuntimeException {
        BurntDish(String dish) { super("burnt: " + dish); }
    }

    // A lazy Mono: the wait is inside it. Each dish that is not soup, salad or roast takes 100 ms.
    static Mono<String> cook(String dish, Set<String> burns) {
        AtomicBoolean offTheStove = new AtomicBoolean();
        return Mono.delay(Duration.ofMillis(MS.getOrDefault(dish, 100L)))
                .doOnSubscribe(s -> most.accumulateAndGet(on.incrementAndGet(), Math::max))
                .doOnNext(tick -> { offTheStove.set(true); on.decrementAndGet(); })
                .doOnCancel(() -> {
                    if (offTheStove.compareAndSet(false, true)) { on.decrementAndGet(); ends.add(dish + ": cancelled at " + now() + " ms"); }
                })
                .<String>handle((tick, sink) -> {
                    if (burns.contains(dish)) sink.error(new BurntDish(dish)); else sink.next(dish);
                })
                .doOnError(e -> ends.add(dish + ": " + e.getClass().getSimpleName() + " at " + now() + " ms"));
    }

    static String timed(Flux<String> plates) {
        ends.clear();
        most.set(0);
        t0 = System.nanoTime();
        List<String> seen = new ArrayList<>();
        plates.doOnNext(p -> seen.add(p + " at " + now())).blockLast();
        return String.join(", ", seen);
    }

    public static void main(String[] args) {
        timed(Flux.just("soup").flatMap(d -> cook(d, Set.of()), 4));   // a silent first run loads the classes
        List<String> ten = IntStream.rangeClosed(1, 10).mapToObj(i -> "dish-" + i).toList();
        timed(Flux.fromIterable(ten).flatMap(d -> cook(d, Set.of()), 4));
        System.out.printf("1. flatMap(cook, 4), ten dishes of 100 ms:  done after %d ms, most on the burners = %d%n", now(), most.get());

        List<String> order = List.of("soup", "salad", "roast");
        System.out.println("2. onErrorResume in the inner Mono:         " + timed(Flux.fromIterable(order)
                .flatMap(d -> cook(d, Set.of("salad")).onErrorResume(BurntDish.class, e -> Mono.just("bread for " + d)), 4)));
        System.out.println("   ends on the stove:                       " + ends);
        System.out.println("3. onErrorResume after flatMap:             " + timed(Flux.fromIterable(order)
                .flatMap(d -> cook(d, Set.of("salad")), 4).onErrorResume(BurntDish.class, e -> Mono.just("bread basket"))));
        System.out.println("   ends on the stove:                       " + ends);

        List<String> twenty = IntStream.rangeClosed(1, 20).mapToObj(i -> "dish-" + i).toList();
        for (int n : new int[] {2, 4, 8}) {
            List<String> plates = new ArrayList<>();
            ends.clear();
            most.set(0);
            t0 = System.nanoTime();
            Flux.fromIterable(twenty).flatMapSequential(d -> cook(d, Set.of()), n).doOnNext(plates::add).blockLast();
            System.out.printf("4. flatMapSequential(cook, %d), 20 dishes:   done after %4d ms, most on the burners = %d, in the order of the ticket: %s%n",
                    n, now(), most.get(), plates.equals(twenty));
        }
    }
}

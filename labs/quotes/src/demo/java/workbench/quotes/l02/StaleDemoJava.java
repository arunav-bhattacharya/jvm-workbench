// Java equivalent with Reactor: an empty Optional from each source switches to the cache
package workbench.quotes.l02;

import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Stream;

/** Four requests in real time: a good day, two on a bad day, and one after the couriers are back. */
public class StaleDemoJava {
    record Price(String price, String provider) {}

    static boolean couriersAreUp = true;
    static String eastgatePrice = "12.41";
    static final Map<String, Price> lastGood = new HashMap<>();             // the cache: the last live price of each town

    static Mono<Optional<Price>> ask(long ms, String price, String provider) {
        return Mono.delay(Duration.ofMillis(couriersAreUp ? ms : 5_000))     // on a bad day, nobody answers in time
                .map(x -> Optional.of(new Price(price, provider)))
                .timeout(Duration.ofMillis(300))
                .onErrorResume(e -> Mono.just(Optional.empty()));
    }

    static String reply(String town) {
        Optional<Price> live = Mono.zip(ask(120, "12.45", "northline"), ask(250, eastgatePrice, "eastgate"), ask(200, "12.43", "fjord"))
                .map(t -> Stream.of(t.getT1(), t.getT2(), t.getT3()).flatMap(Optional::stream).min(Comparator.comparing(Price::price)))
                .block();
        if (live.isPresent()) {
            lastGood.put(town, live.get());                                   // only a live price goes into the cache
            return "OK " + town + " " + live.get().price() + " " + live.get().provider();
        }
        Price old = lastGood.get(town);
        return old == null ? "ERR no quote for " + town : "STALE " + town + " " + old.price() + " " + old.provider();
    }

    static void request(String what, String town) {
        long t0 = System.nanoTime();
        String line = reply(town);
        System.out.printf("%-22s %3d ms  %-34s cache: %s%n", what, (System.nanoTime() - t0) / 1_000_000, line,
                lastGood.containsKey(town) ? lastGood.get(town).price() : "empty");
    }

    public static void main(String[] args) {
        request("a good day", "LISBON");
        couriersAreUp = false;
        request("nobody answers", "LISBON");
        request("nobody, and no cache", "ATHENS");
        couriersAreUp = true;
        eastgatePrice = "12.39";
        request("the couriers are back", "LISBON");
    }
}

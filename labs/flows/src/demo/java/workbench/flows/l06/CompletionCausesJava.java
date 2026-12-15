package workbench.flows.l06;

import reactor.core.publisher.Flux;
import reactor.core.publisher.SignalType;

import java.io.IOException;
import java.util.EnumMap;
import java.util.Map;

// Closest Java equivalent of onCompletion: Reactor's doFinally, which gets a signal type instead of a cause.
public class CompletionCausesJava {

    static void quietly(Runnable r) {
        try { r.run(); } catch (RuntimeException ignored) { }
    }

    public static void main(String[] args) {
        System.out.println("== doFinally: how did the Flux end?");
        Flux.just(1, 2).doFinally(s -> System.out.println("  success:            " + s)).blockLast();
        quietly(() -> Flux.concat(Flux.just(1), Flux.<Integer>error(new IOException("line dropped")))
                .doFinally(s -> System.out.println("  upstream failure:   " + s)).blockLast());
        Flux.just(1, 2, 3).doFinally(s -> System.out.println("  above take(1):      " + s))
                .take(1).doFinally(s -> System.out.println("  below take(1):      " + s)).blockLast();

        System.out.println("== a tally of five orders that each end with next()");
        Map<SignalType, Integer> tally = new EnumMap<>(SignalType.class);
        for (int i = 0; i < 5; i++) Flux.just("loaf").doFinally(s -> tally.merge(s, 1, Integer::sum)).next().block();
        System.out.println("  " + tally);

        System.out.println("== terminal operators");
        for (var c : new Object[][] {{"Flux.empty().single()", Flux.empty()}, {"Flux.just(1, 2).single()", Flux.just(1, 2)}}) {
            try {
                System.out.printf("  %-28s %s%n", c[0], ((Flux<?>) c[1]).single().block());
            } catch (RuntimeException e) {
                System.out.printf("  %-28s throws %s: %s%n", c[0], e.getClass().getName(), e.getMessage());
            }
        }
    }
}

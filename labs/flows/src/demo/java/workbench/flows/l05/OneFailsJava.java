package workbench.flows.l05;

import reactor.core.publisher.Flux;

import java.time.Duration;
import java.util.function.Supplier;

// Java equivalent with Reactor: Flux.merge, Flux.combineLatest and flatMap, and one source that fails.
// Real time: the printed times change from run to run.
public class OneFailsJava {
    static long t0;
    static boolean quiet;

    static void log(String msg) {
        long ms = (System.nanoTime() - t0) / 1_000_000;
        if (!quiet) System.out.println(String.format("%5d ms  %s", ms, msg));
    }

    // An order from a table comes each 100 ms, and an order by phone comes each 70 ms.
    static Flux<String> table() {
        return Flux.interval(Duration.ofMillis(100)).take(3).map(i -> "table-" + i)
                .doOnCancel(() -> log("  table ended: cancelled"));
    }

    static Flux<String> phone(int lineDownAt) {
        return Flux.interval(Duration.ofMillis(70)).take(4).map(i -> {
            if (i == lineDownAt) throw new IllegalStateException("the phone line is down");
            return "phone-" + i;
        });
    }

    static void scenario(String title, Supplier<Flux<String>> orders) {
        if (!quiet) System.out.println("== " + title);
        t0 = System.nanoTime();
        try {
            orders.get().doOnNext(o -> log("    kitchen got " + o)).blockLast();
            log("done");
        } catch (IllegalStateException e) {
            log("the caller caught " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        for (boolean warmUp : new boolean[] {true, false}) {   // a silent first round loads the classes
            quiet = warmUp;
            scenario("Flux.merge(table, phone): each order when it comes", () -> Flux.merge(table(), phone(-1)));
            scenario("Flux.merge, and the phone line fails at 210 ms", () -> Flux.merge(table(), phone(2)));
            scenario("Flux.combineLatest, and the phone line fails at 210 ms",
                    () -> Flux.combineLatest(table(), phone(2), (t, p) -> t + " with " + p));
            scenario("flatMap, and the inner Flux of the phone fails at 210 ms",
                    () -> Flux.just("table", "phone").flatMap(door -> door.equals("table") ? table() : phone(2)));
        }
    }
}

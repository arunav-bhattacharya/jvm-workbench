package workbench.flows.l07;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.Function;
import reactor.core.Disposable;
import reactor.core.publisher.Flux;

// Java equivalent: publish() makes one connection, and autoConnect(n) or refCount(n) says when it starts.
// Real time: an order comes each 100 ms, the grill starts at 250 ms and the dessert station at 520 ms.
public class OrderRailJava {

    static void rail(String label, Function<Flux<String>, Flux<String>> share) throws InterruptedException {
        Flux<String> orders = Flux.interval(Duration.ofMillis(100)).map(i -> "order-" + i);
        List<String> grill = Collections.synchronizedList(new ArrayList<>());
        List<String> desserts = Collections.synchronizedList(new ArrayList<>());
        Flux<String> shared = share.apply(orders);
        Thread.sleep(250);
        Disposable a = shared.subscribe(grill::add);
        Thread.sleep(270);
        Disposable b = shared.subscribe(desserts::add);
        Thread.sleep(240);
        System.out.printf("  %-24s grill=%s  desserts=%s%n", label, List.copyOf(grill), List.copyOf(desserts));
        a.dispose();
        b.dispose();
    }

    public static void main(String[] args) throws InterruptedException {
        rail("warm-up", f -> f.publish().autoConnect(0));
        System.out.println("== what each station has at 760 ms");
        rail("publish().autoConnect(0)", f -> f.publish().autoConnect(0));
        rail("publish().refCount()", f -> f.publish().refCount());
        rail("publish().autoConnect(2)", f -> f.publish().autoConnect(2));
    }
}

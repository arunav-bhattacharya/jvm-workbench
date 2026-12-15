// Java equivalent of PoliteLoop.kt, with Reactor. take(1) stops the source with a cancel() call on the
// subscription, and no exception goes through the code of the source. So the catch has nothing to catch.
package workbench.flows.l02;

import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.publisher.Flux;

public class PoliteLoopJava {
    public static void main(String[] args) {
        System.out.println("=== catch (RuntimeException e) around sink.next, then take(1)");
        AtomicInteger warnings = new AtomicInteger(), nextCalls = new AtomicInteger(), afterCancel = new AtomicInteger();
        Flux<Integer> dishes = Flux.create(sink -> {
            for (int dish = 1; dish <= 1_000; dish++) {
                try {
                    if (sink.isCancelled()) afterCancel.incrementAndGet();
                    nextCalls.incrementAndGet();
                    sink.next(dish);
                } catch (RuntimeException e) {
                    warnings.incrementAndGet();
                }
            }
            sink.complete();
        });
        var got = dishes.take(1).collectList().block();
        System.out.println("block returned. got=" + got + ", next calls=" + nextCalls + ", warnings=" + warnings);
        System.out.println("next calls after the cancel: " + afterCancel + " (the sink drops these values)");
    }
}

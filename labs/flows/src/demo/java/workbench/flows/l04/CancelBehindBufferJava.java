package workbench.flows.l04;

import org.reactivestreams.Subscription;
import reactor.core.publisher.BaseSubscriber;
import reactor.core.publisher.Flux;

import java.util.ArrayList;
import java.util.List;
import java.util.function.UnaryOperator;

// Java equivalent with Reactor: a subscriber cancels its subscription when it gets value 3.
// How many values come after that? All of this runs on the main thread.
public class CancelBehindBufferJava {

    static void selfCancel(String label, UnaryOperator<Flux<Integer>> op) {
        List<Integer> seen = new ArrayList<>();
        op.apply(Flux.range(1, 100)).subscribe(new BaseSubscriber<Integer>() {
            @Override protected void hookOnSubscribe(Subscription s) { request(Long.MAX_VALUE); }
            @Override protected void hookOnNext(Integer value) { seen.add(value); if (value == 3) cancel(); }
        });
        System.out.printf("%-34s got %2d values in all: %2d after the cancel at 3%n", label, seen.size(), seen.size() - 3);
    }

    public static void main(String[] args) {
        selfCancel("Flux.range(1, 100)", f -> f);
        selfCancel("onBackpressureBuffer(10)", f -> f.onBackpressureBuffer(10));
        selfCancel("onBackpressureBuffer()", Flux::onBackpressureBuffer);
    }
}

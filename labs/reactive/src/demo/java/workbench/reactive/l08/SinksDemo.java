package workbench.reactive.l08;

import reactor.core.Disposable;
import reactor.core.publisher.Sinks;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** One script on four kinds of sink. Which subscriber gets which item? */
public class SinksDemo {
    static void script(String kind, Sinks.Many<Integer> sink) {
        List<String> a = new CopyOnWriteArrayList<>();
        List<String> b = new CopyOnWriteArrayList<>();
        List<String> c = new CopyOnWriteArrayList<>();
        List<Sinks.EmitResult> results = new ArrayList<>();

        results.add(sink.tryEmitNext(1));                     // no subscriber is there
        Disposable first = listen(sink, a);
        results.add(sink.tryEmitNext(2));
        Disposable second = listen(sink, b);
        results.add(sink.tryEmitNext(3));
        first.dispose();
        second.dispose();                                     // each subscriber left
        listen(sink, c);
        results.add(sink.tryEmitNext(4));

        System.out.println(kind);
        System.out.println("   A, there before item 2:   " + a);
        System.out.println("   B, there before item 3:   " + b);
        System.out.println("   C, after A and B left:    " + c);
        System.out.println("   the four results:         " + results);
    }

    static Disposable listen(Sinks.Many<Integer> sink, List<String> got) {
        return sink.asFlux().subscribe(
                item -> got.add("" + item),
                error -> got.add("error: " + error.getMessage()),
                () -> got.add("completed"));
    }

    public static void main(String[] args) {
        script("1. multicast().onBackpressureBuffer()", Sinks.many().multicast().onBackpressureBuffer());
        script("2. multicast().directBestEffort()", Sinks.many().multicast().directBestEffort());
        script("3. replay().limit(2)", Sinks.many().replay().limit(2));
        script("4. unicast().onBackpressureBuffer()", Sinks.many().unicast().onBackpressureBuffer());
    }
}

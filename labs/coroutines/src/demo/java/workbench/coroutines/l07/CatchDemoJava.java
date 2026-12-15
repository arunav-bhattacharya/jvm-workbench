// Java equivalent of CatchDemo.kt: onErrorResume only handles errors from above it, like catch,
// and doFinally runs on every way out, like onCompletion. An exception thrown in the subscriber's
// own lambda is not an upstream error: no operator above it gets to "handle" it.
// Pass "try" for a producer in plain Java with try and catch around its callback: it also catches the
// exception of the consumer, and no check stops it.
package workbench.coroutines.l07;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.function.Consumer;
import reactor.core.publisher.Flux;

public class CatchDemoJava {
    public static void main(String[] args) {
        String failIn = args.length > 0 ? args[0] : "upstream"; // or "collector", or "try"
        if (failIn.equals("try")) {
            wrongProducer(item -> {
                System.out.println("consume " + item);
                if (item.equals("eggs")) throw new IllegalStateException("pantry shelf full");
            });
            System.out.println("the producer returned normally");
            return;
        }
        Flux<String> lines = Flux.concat(
            Flux.just("flour,2000,g", "eggs,12,pcs"),
            failIn.equals("upstream")
                ? Flux.error(new UncheckedIOException(new IOException("delivery note torn")))
                : Flux.just("butter,250,g"));
        try {
            lines
                .map(l -> l.substring(0, l.indexOf(',')))
                .doFinally(signal -> System.out.println("doFinally: signal = " + signal))
                .onErrorResume(e -> { System.out.println("onErrorResume: " + e); return Flux.just("ABORTED"); })
                .doOnNext(item -> {
                    System.out.println("consume " + item);
                    if (failIn.equals("collector") && item.equals("eggs")) throw new IllegalStateException("pantry shelf full");
                })
                .blockLast();
            System.out.println("blockLast returned normally");
        } catch (RuntimeException e) {
            System.out.println("the caller got: " + e);
        }
    }

    static void wrongProducer(Consumer<String> emit) {
        try {
            emit.accept("flour");
            emit.accept("eggs");
        } catch (RuntimeException e) {   // wrong: this also catches the exception of the consumer
            System.out.println("the producer caught: " + e);
            emit.accept("ABORTED");
        }
    }
}

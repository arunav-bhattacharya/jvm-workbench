// Java twin of ReadOnlyDemo.kt with Reactor: the class keeps the sink private and gives callers a Flux.
// A getter that returns the sink object with a read-only type is the twin of the upcast.
// For this sink, asFlux() returns an object that is also a Sinks.Many; hide() makes a new read-only object.
package workbench.coroutines.l08;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Sinks;

public class ReadOnlyDemoJava {
    /** The getter returns the object of the sink, with the type Object for the callers. */
    static class UpcastBoard {
        private final Sinks.Many<String> status = Sinks.many().replay().latestOrDefault("WAITING");
        Object status() { return status; }
        void cook() { status.tryEmitNext("COOKING"); }
    }

    /** The getter returns asFlux(). */
    static class FluxBoard {
        private final Sinks.Many<String> status = Sinks.many().replay().latestOrDefault("WAITING");
        Flux<String> status() { return status.asFlux(); }
        void cook() { status.tryEmitNext("COOKING"); }
    }

    /** The getter returns asFlux().hide(): a new read-only object around the private sink. */
    static class HiddenBoard {
        private final Sinks.Many<String> status = Sinks.many().replay().latestOrDefault("WAITING");
        Flux<String> status() { return status.asFlux().hide(); }
        void cook() { status.tryEmitNext("COOKING"); }
    }

    /** A caller that tries to get the sink back with a cast. */
    @SuppressWarnings("unchecked")
    static void castAndWrite(String label, Object status, Flux<String> view) {
        if (status instanceof Sinks.Many<?> sink) {
            ((Sinks.Many<String>) sink).tryEmitNext("CHANGED BY A CALLER");
            System.out.printf("%-24s the cast to Sinks.Many worked; value = %s%n", label, view.blockFirst());
        } else {
            System.out.printf("%-24s the cast to Sinks.Many failed; value = %s%n", label, view.blockFirst());
        }
    }

    public static void main(String[] args) {
        UpcastBoard upcast = new UpcastBoard();
        FluxBoard flux = new FluxBoard();
        HiddenBoard hidden = new HiddenBoard();
        upcast.cook();
        flux.cook();
        hidden.cook();
        castAndWrite("the sink as an Object:", upcast.status(), upcast.status.asFlux());
        castAndWrite("asFlux():", flux.status(), flux.status());
        castAndWrite("asFlux().hide():", hidden.status(), hidden.status());
    }
}

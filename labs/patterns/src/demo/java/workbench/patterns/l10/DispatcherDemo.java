package workbench.patterns.l10;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Mediator: the bike, the van, the counter and the stock room talk only to the dispatcher. */
public class DispatcherDemo {
    interface Colleague { void receive(String message); }

    static final class Dispatcher {
        private final Map<String, List<Colleague>> routes = new HashMap<>();
        void on(String message, Colleague c) { routes.computeIfAbsent(message, k -> new ArrayList<>()).add(c); }
        void send(String from, String message) {
            System.out.println(from + " says: " + message);
            routes.getOrDefault(message, List.of()).forEach(c -> c.receive(message));
        }
    }

    record Bike(Dispatcher dispatcher, int parcelKg) implements Colleague {
        public void receive(String message) {
            if (message.equals("packed") && parcelKg > 10) dispatcher.send("bike", "too heavy");   // it names no van
            else System.out.println("  bike: rides");
        }
    }

    public static void main(String[] args) {
        Dispatcher dispatcher = new Dispatcher();
        Colleague van = message -> System.out.println("  van: comes for the parcel");
        Colleague counter = message -> System.out.println("  counter: sends a text to the customer");

        dispatcher.on("packed", new Bike(dispatcher, 30));           // the rules: who hears what
        dispatcher.on("packed", counter);
        dispatcher.on("too heavy", van);

        dispatcher.send("stock room", "packed");
    }
}
